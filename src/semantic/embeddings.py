from __future__ import annotations

import logging
from typing import List, Optional

import numpy as np

logger = logging.getLogger("SEMANTIC_EMBEDDINGS")


class EmbeddingProvider:
    """
    Offline-capable embedding provider using Hugging Face Transformers + PyTorch.
    Supports intfloat/multilingual-e5-small (with query:/passage: prefixes).
    """

    DEFAULT_MODEL = "intfloat/multilingual-e5-small"

    def __init__(
        self,
        model_name_or_path: str = DEFAULT_MODEL,
        device: str = "cpu",
        local_files_only: bool = True,
    ):
        self.model_name_or_path = model_name_or_path
        self.device = device
        self.local_files_only = local_files_only
        self._tokenizer = None
        self._model = None
        self._is_e5 = "e5" in model_name_or_path.lower()

    def load(self) -> bool:
        if self._model is not None:
            return True
        try:
            from transformers import AutoModel, AutoTokenizer

            self._tokenizer = AutoTokenizer.from_pretrained(
                self.model_name_or_path,
                local_files_only=self.local_files_only,
            )
            self._model = AutoModel.from_pretrained(
                self.model_name_or_path,
                local_files_only=self.local_files_only,
            )
            self._model.to(self.device)
            self._model.eval()
            return True
        except Exception as exc:
            logger.warning(
                "Could not load embedding model '%s' (local_files_only=%s): %s",
                self.model_name_or_path,
                self.local_files_only,
                exc,
            )
            return False

    def encode(self, texts: List[str], is_query: bool = False, batch_size: int = 32) -> Optional[np.ndarray]:
        if not texts:
            return np.zeros((0, 0), dtype=np.float32)
        if not self.load():
            return None

        import torch

        prepared = (
            [f"{'query' if is_query else 'passage'}: {t}" for t in texts]
            if self._is_e5
            else list(texts)
        )

        all_embeddings: List[np.ndarray] = []
        for i in range(0, len(prepared), batch_size):
            batch = prepared[i : i + batch_size]
            encoded = self._tokenizer(
                batch,
                padding=True,
                truncation=True,
                max_length=128,
                return_tensors="pt",
            )
            encoded = {k: v.to(self.device) for k, v in encoded.items()}
            with torch.no_grad():
                outputs = self._model(**encoded)
                mask = encoded["attention_mask"].unsqueeze(-1).expand(outputs.last_hidden_state.size()).float()
                summed = torch.sum(outputs.last_hidden_state * mask, dim=1)
                counts = torch.clamp(mask.sum(dim=1), min=1e-9)
                mean_pooled = summed / counts
                normalized = torch.nn.functional.normalize(mean_pooled, p=2, dim=1)
                all_embeddings.append(normalized.detach().cpu().numpy())

        return np.vstack(all_embeddings)
