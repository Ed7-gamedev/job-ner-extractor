from __future__ import annotations

from typing import Tuple

import numpy as np


def cosine_similarity_matrix(queries: np.ndarray, corpus: np.ndarray) -> np.ndarray:
    """Compute cosine similarity assuming L2-normalized rows, with safe fallback."""
    if queries.size == 0 or corpus.size == 0:
        return np.zeros((queries.shape[0], corpus.shape[0]), dtype=np.float32)
    q_norm = queries / np.clip(np.linalg.norm(queries, axis=1, keepdims=True), 1e-9, None)
    c_norm = corpus / np.clip(np.linalg.norm(corpus, axis=1, keepdims=True), 1e-9, None)
    return np.matmul(q_norm, c_norm.T)


def best_match(sim_row: np.ndarray) -> Tuple[int, float]:
    """Return (best_index, best_score) for a 1D similarity vector."""
    idx = int(np.argmax(sim_row))
    return idx, float(sim_row[idx])
