from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

logger = logging.getLogger("NER_MODEL_LOADER")


class TransformerModelLoader:
    """
    Loads local PyTorch or ONNX Runtime token classification models
    without requiring external API calls.
    """

    def __init__(
        self,
        model_path: str | Path = "models/transformer",
        onnx_path: str | Path | None = None,
        use_onnx: bool = False,
        device: str = "cpu",
        local_files_only: bool = True,
    ):
        self.model_path = Path(model_path)
        self.onnx_path = Path(onnx_path) if onnx_path else None
        self.use_onnx = use_onnx
        self.device = device
        self.local_files_only = local_files_only

    def _load_id2label(self) -> Dict[int, str]:
        config_path = self.model_path / "config.json"
        if config_path.exists():
            with open(config_path, "r", encoding="utf-8") as fh:
                cfg = json.load(fh)
            raw_map = cfg.get("id2label", {})
            return {int(k): v for k, v in raw_map.items()}
        return {}

    def load(self) -> Tuple[Optional[Any], Optional[Any], Dict[int, str], str]:
        """
        Returns (tokenizer, model_or_session, id2label, backend_type).
        Returns (None, None, {}, 'unavailable') if no local model weights exist.
        """
        if not self.model_path.exists():
            logger.info("Transformer model directory not found at %s", self.model_path)
            return None, None, {}, "unavailable"

        try:
            from transformers import AutoTokenizer

            tokenizer = AutoTokenizer.from_pretrained(
                str(self.model_path),
                local_files_only=self.local_files_only,
            )
        except Exception as exc:
            logger.warning("Failed to load tokenizer from %s: %s", self.model_path, exc)
            return None, None, {}, "unavailable"

        if self.use_onnx and self.onnx_path and self.onnx_path.exists():
            try:
                import onnxruntime as ort

                sess_opts = ort.SessionOptions()
                sess_opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
                session = ort.InferenceSession(
                    str(self.onnx_path),
                    sess_options=sess_opts,
                    providers=["CPUExecutionProvider"],
                )
                id2label = self._load_id2label()
                return tokenizer, session, id2label, "onnx"
            except Exception as exc:
                logger.warning("Failed to load ONNX model %s: %s", self.onnx_path, exc)

        try:
            from transformers import AutoModelForTokenClassification

            model = AutoModelForTokenClassification.from_pretrained(
                str(self.model_path),
                local_files_only=self.local_files_only,
            )
            model.to(self.device)
            model.eval()
            id2label = {int(k): v for k, v in model.config.id2label.items()}
            return tokenizer, model, id2label, "pytorch"
        except Exception as exc:
            logger.warning("Failed to load PyTorch model from %s: %s", self.model_path, exc)
            return None, None, {}, "unavailable"
