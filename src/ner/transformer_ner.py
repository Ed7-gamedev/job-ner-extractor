from __future__ import annotations

from pathlib import Path
from typing import List, Optional

import numpy as np

from src.ner.base import BaseNER
from src.ner.decoder import BIODecoder
from src.ner.model_loader import TransformerModelLoader
from src.schemas.entities import Entity


def _softmax(logits: np.ndarray) -> np.ndarray:
    shifted = logits - np.max(logits, axis=-1, keepdims=True)
    exp = np.exp(shifted)
    return exp / np.sum(exp, axis=-1, keepdims=True)


class TransformerNER(BaseNER):
    """
    Multilingual Transformer NER based on XLM-RoBERTa Base.
    Supports both PyTorch and INT8/FP32 ONNX Runtime CPU inference.
    """

    name = "transformer"

    def __init__(
        self,
        model_path: str | Path = "models/transformer",
        onnx_path: str | Path | None = None,
        use_onnx: bool = False,
        device: str = "cpu",
        max_length: int = 256,
        confidence_threshold: float = 0.50,
        local_files_only: bool = True,
    ):
        self.max_length = max_length
        self.device = device
        loader = TransformerModelLoader(
            model_path=model_path,
            onnx_path=onnx_path,
            use_onnx=use_onnx,
            device=device,
            local_files_only=local_files_only,
        )
        self.tokenizer, self.model, self.id2label, self.backend = loader.load()
        self.decoder = BIODecoder(
            id2label=self.id2label,
            confidence_threshold=confidence_threshold,
        )

    def is_available(self) -> bool:
        return self.tokenizer is not None and self.model is not None and bool(self.id2label)

    def extract(self, text: str) -> List[Entity]:
        if not self.is_available() or not text:
            return []

        encoded = self.tokenizer(
            text,
            return_offsets_mapping=True,
            truncation=True,
            max_length=self.max_length,
            return_tensors="np" if self.backend == "onnx" else "pt",
        )
        offset_mapping = encoded.pop("offset_mapping")[0].tolist()

        if self.backend == "onnx":
            ort_inputs = {
                "input_ids": encoded["input_ids"].astype(np.int64),
                "attention_mask": encoded["attention_mask"].astype(np.int64),
            }
            logits = self.model.run(None, ort_inputs)[0][0]
        else:
            import torch

            inputs = {k: v.to(self.device) for k, v in encoded.items()}
            with torch.no_grad():
                outputs = self.model(**inputs)
                logits = outputs.logits[0].detach().cpu().numpy()

        probs_matrix = _softmax(logits)
        pred_ids = np.argmax(probs_matrix, axis=-1).tolist()
        pred_probs = np.max(probs_matrix, axis=-1).tolist()

        return self.decoder.decode(
            text=text,
            pred_ids=pred_ids,
            probs=pred_probs,
            offset_mapping=[tuple(pair) for pair in offset_mapping],
            source="transformer",
        )
