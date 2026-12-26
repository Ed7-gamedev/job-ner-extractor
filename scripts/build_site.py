"""Builds the static site: interface + Python pipeline + (optional) ONNX model."""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import zipfile
from pathlib import Path
from typing import Any, Dict, Optional

import yaml

ROOT = Path(__file__).resolve().parents[1]
PACKAGES = ["ner", "normalizers", "ontology", "pipeline", "preprocessing", "regex", "schemas", "semantic"]
MODEL_FILES = ["model_quantized.onnx", "config.json", "tokenizer.json", "tokenizer_config.json"]
PART_BYTES = 90 * 1000 * 1000


def _pack_pipeline(target: Path) -> None:
    files = [ROOT / "web" / "bridge.py"]
    for package in PACKAGES:
        files += sorted((ROOT / "src" / package).glob("*.py"))
    data = sorted((ROOT / "src" / "ontology" / "data").glob("*.json"))
    if not data:
        raise FileNotFoundError("src/ontology/data/*.json is missing: the ontology would be empty")
    files += data + sorted((ROOT / "config").glob("*.yaml"))

    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            name = "bridge.py" if path.name == "bridge.py" else path.relative_to(ROOT).as_posix()
            archive.write(path, name)


def _add_model(model_dir: Path, out: Path, part_bytes: int) -> Optional[Dict[str, Any]]:
    missing = [name for name in MODEL_FILES if not (model_dir / name).is_file()]
    if missing:
        print(f"Model skipped, missing: {', '.join(missing)}")
        return None

    source = model_dir / MODEL_FILES[0]
    digest = hashlib.sha256()
    with open(source, "rb") as fh:
        while chunk := fh.read(1 << 20):
            digest.update(chunk)
    version = digest.hexdigest()[:12]

    folder = out / "model" / version
    folder.mkdir(parents=True)
    parts = []
    with open(source, "rb") as fh:
        while chunk := fh.read(part_bytes):
            part = folder / f"model.onnx.{len(parts):02d}"
            part.write_bytes(chunk)
            parts.append(part.relative_to(out).as_posix())
    for name in MODEL_FILES[1:]:
        shutil.copy2(model_dir / name, folder / name)

    settings = yaml.safe_load((ROOT / "config" / "settings.yaml").read_text(encoding="utf-8"))
    prefix = f"model/{version}"
    return {
        "version": version,
        "bytes": source.stat().st_size,
        "parts": parts,
        "config": f"{prefix}/config.json",
        "tokenizer": f"{prefix}/tokenizer.json",
        "tokenizerConfig": f"{prefix}/tokenizer_config.json",
        "maxLength": settings["ner"]["max_length"],
    }


def build(out: Path, model_dir: Optional[Path] = None, part_bytes: int = PART_BYTES) -> Dict[str, Any]:
    if out.exists():
        if any(out.iterdir()) and not (out / "site-config.json").is_file():
            raise FileExistsError(f"{out} exists and is not a previous build; choose another folder")
        shutil.rmtree(out)
    shutil.copytree(ROOT / "web", out, ignore=shutil.ignore_patterns("*.py", "__pycache__"))
    _pack_pipeline(out / "pipeline.zip")

    config: Dict[str, Any] = {"engine": "browser"}
    model = _add_model(model_dir, out, part_bytes) if model_dir else None
    if model:
        config["model"] = model
    (out / "site-config.json").write_text(json.dumps(config, indent=2), encoding="utf-8")
    return config


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "dist")
    parser.add_argument("--model", type=Path, default=None, help="Folder written by export_onnx.py")
    args = parser.parse_args()
    print(json.dumps(build(args.out, args.model), indent=2))
