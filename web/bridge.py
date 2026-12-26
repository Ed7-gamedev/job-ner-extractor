"""Runs the existing extraction pipeline inside the browser (Pyodide).

JavaScript runs the transformer and hands its token predictions to `extract`;
everything else is the same Python code the FastAPI server uses.
"""
from __future__ import annotations

import json
from typing import Any, Dict, List, Optional

import src.pipeline.orchestrator as orchestrator
from src.ner.base import BaseNER
from src.ner.decoder import BIODecoder
from src.schemas.entities import Entity


class _DoneFuture:
    def __init__(self, value: Any):
        self._value = value

    def result(self) -> Any:
        return self._value


class _SerialExecutor:
    """Stand-in for ThreadPoolExecutor: WebAssembly cannot start threads."""

    def __init__(self, *args: Any, **kwargs: Any):
        pass

    def __enter__(self) -> "_SerialExecutor":
        return self

    def __exit__(self, *exc: Any) -> None:
        return None

    def submit(self, fn: Any, *args: Any) -> _DoneFuture:
        return _DoneFuture(fn(*args))


class _PrecomputedNER(BaseNER):
    """Decodes token predictions that were computed outside Python."""

    name = "transformer"

    def __init__(self) -> None:
        self.tokens: Optional[Dict[str, Any]] = None
        self.threshold = 0.50

    def is_available(self) -> bool:
        return self.tokens is not None

    def extract(self, text: str) -> List[Entity]:
        if self.tokens is None:
            return []
        decoder = BIODecoder(
            id2label={int(k): v for k, v in self.tokens["id2label"].items()},
            confidence_threshold=self.threshold,
        )
        return decoder.decode(
            text=text,
            pred_ids=self.tokens["pred_ids"],
            probs=self.tokens["probs"],
            offset_mapping=[tuple(pair) for pair in self.tokens["offsets"]],
            source="transformer",
        )


_ner = _PrecomputedNER()
_pipeline: Optional[orchestrator.HybridExtractionPipeline] = None


def _get_pipeline() -> orchestrator.HybridExtractionPipeline:
    global _pipeline
    if _pipeline is None:
        _pipeline = orchestrator.HybridExtractionPipeline(ner_backend=_ner, use_semantic=False)
        _ner.threshold = _pipeline.settings.get("ner", {}).get("confidence_threshold", 0.50)
    return _pipeline


def normalize(text: str) -> str:
    """Return the text exactly as the NER model must see it."""
    normalized, _ = _get_pipeline().normalizer.normalize(text)
    return normalized


def extract(text: str, tokens_json: Optional[str] = None) -> str:
    """Run the pipeline and return the API response as JSON.

    `tokens_json` holds pred_ids, probs, offsets (code points of the normalized
    text) and id2label. Without it, only rules and ontology run.
    """
    pipeline = _get_pipeline()
    _ner.tokens = json.loads(tokens_json) if tokens_json else None
    original_executor = orchestrator.ThreadPoolExecutor
    orchestrator.ThreadPoolExecutor = _SerialExecutor
    try:
        response = pipeline.process(text)
    finally:
        orchestrator.ThreadPoolExecutor = original_executor
        used_model = _ner.tokens is not None
        _ner.tokens = None

    payload = response.model_dump()
    payload["metadata"]["models_used"] = ["xlm-roberta-base (INT8)"] if used_model else []
    return json.dumps(payload, ensure_ascii=False)
