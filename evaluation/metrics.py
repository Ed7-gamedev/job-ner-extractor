from __future__ import annotations

from typing import Dict, Iterable, Set, Tuple

Span = Tuple[int, int, str]


def compute_span_metrics(
    gold_docs: Iterable[Set[Span]],
    pred_docs: Iterable[Set[Span]],
) -> Dict[str, float]:
    """Compute exact-span micro Precision, Recall, and F1 across documents."""
    tp = fp = fn = 0
    for gold, pred in zip(gold_docs, pred_docs):
        tp += len(gold & pred)
        fp += len(pred - gold)
        fn += len(gold - pred)

    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0
    return {
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
        "tp": tp,
        "fp": fp,
        "fn": fn,
    }
