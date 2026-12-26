"""Converts a trained checkpoint to INT8 ONNX and checks it against the original."""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from pathlib import Path
from typing import Dict, List

import numpy as np
import onnxruntime as ort
import torch
from onnxruntime.quantization import QuantType, quantize_dynamic
from tokenizers import Tokenizer
from transformers import AutoModelForTokenClassification

TEXTS = [
    "We need a Senior Python Developer with 5+ years of experience in Django and AWS. Location: Lisbon.",
    "Vaga para Engenheiro de Software Sênior em São Paulo com Python, FastAPI e Docker. Salário R$ 12.000.",
    "Procuramos Engenheiro de Dados com Spark, PostgreSQL e Azure. Graduação em Ciência da Computação.",
    "Buscamos Desarrollador Frontend con React, TypeScript y Azure en Madrid. Se valora inglés.",
    "Nous recherchons un Développeur Backend maîtrisant Java, Spring Boot et Kubernetes à Paris.",
    "Data Analyst, hybrid, Dublin. SQL, Power BI and Excel. Certification: AWS Cloud Practitioner.",
    "Pessoa desenvolvedora Front-end com Vue.js, GraphQL e Git. Trabalho remoto, contrato PJ.",
    "DevOps Engineer: Terraform, Jenkins, Linux, Google Cloud. Fintech in London.",
]


def _compare(model: torch.nn.Module, onnx_path: Path, tokenizer: Tokenizer) -> Dict[str, float]:
    session = ort.InferenceSession(str(onnx_path), providers=["CPUExecutionProvider"])
    labels = {int(k): v for k, v in model.config.id2label.items()}
    total = same = entity_total = entity_same = 0
    for text in TEXTS:
        encoding = tokenizer.encode(text)
        ids = np.array([encoding.ids], dtype=np.int64)
        mask = np.ones_like(ids)
        with torch.no_grad():
            original = model(torch.from_numpy(ids), torch.from_numpy(mask)).logits[0].argmax(-1).numpy()
        converted = session.run(["logits"], {"input_ids": ids, "attention_mask": mask})[0][0].argmax(-1)
        total += len(original)
        same += int((original == converted).sum())
        relevant = (original != 0) | (converted != 0)
        entity_total += int(relevant.sum())
        entity_same += int((original == converted)[relevant].sum())
        for i in np.flatnonzero(original != converted):
            print(f"  {encoding.tokens[i]!r}: {labels[original[i]]} -> {labels[converted[i]]}")
    return {
        "token_agreement": round(same / total, 4),
        "entity_agreement": round(entity_same / entity_total, 4) if entity_total else 1.0,
        "tokens": total,
    }


def export(checkpoint: Path, out: Path) -> Dict[str, float]:
    out.mkdir(parents=True, exist_ok=True)
    model = AutoModelForTokenClassification.from_pretrained(
        str(checkpoint), local_files_only=True, attn_implementation="eager"
    ).eval()
    tokenizer = Tokenizer.from_file(str(checkpoint / "tokenizer.json"))

    full = out / "model_fp32.onnx"
    ids = torch.tensor([tokenizer.encode(TEXTS[0]).ids])
    axes = {0: "batch", 1: "sequence"}
    torch.onnx.export(
        model,
        (ids, torch.ones_like(ids)),
        str(full),
        input_names=["input_ids", "attention_mask"],
        output_names=["logits"],
        dynamic_axes={"input_ids": axes, "attention_mask": axes, "logits": axes},
        opset_version=17,
        dynamo=False,
    )
    small = out / "model_quantized.onnx"
    quantize_dynamic(str(full), str(small), weight_type=QuantType.QInt8)
    full.unlink()

    for name in ("config.json", "tokenizer.json", "tokenizer_config.json"):
        shutil.copy2(checkpoint / name, out / name)
    report = _compare(model, small, tokenizer)
    report["megabytes"] = round(small.stat().st_size / 1e6, 1)
    return report


def main(argv: List[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--min-agreement", type=float, default=0.95)
    args = parser.parse_args(argv)

    report = export(args.checkpoint, args.out)
    print(json.dumps(report))
    if summary := os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(summary, "a", encoding="utf-8") as fh:
            fh.write(
                f"### Model conversion\n\n| Size | Same prediction, all tokens | Same prediction, entity tokens |\n"
                f"|---|---|---|\n| {report['megabytes']} MB | {report['token_agreement']:.1%} "
                f"| {report['entity_agreement']:.1%} |\n"
            )
    if report["token_agreement"] < args.min_agreement:
        print(f"INT8 model differs too much from the original (minimum {args.min_agreement:.0%}).")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
