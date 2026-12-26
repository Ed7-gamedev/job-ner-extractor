from __future__ import annotations

from typing import Dict, List, Optional, Sequence, Tuple

from src.schemas.entities import Entity


class BIODecoder:
    """
    Decodes token-level BIO tag sequences and token probabilities into
    character-aligned Entity objects.
    """

    def __init__(self, id2label: Dict[int, str], confidence_threshold: float = 0.50):
        self.id2label = id2label
        self.confidence_threshold = confidence_threshold

    def decode(
        self,
        text: str,
        pred_ids: Sequence[int],
        probs: Sequence[float],
        offset_mapping: Sequence[Tuple[int, int]],
        source: str = "transformer",
    ) -> List[Entity]:
        entities: List[Entity] = []
        current_label: Optional[str] = None
        current_start: int = -1
        current_end: int = -1
        current_scores: List[float] = []

        def flush() -> None:
            nonlocal current_label, current_start, current_end, current_scores
            if current_label is None or current_start < 0 or current_end <= current_start:
                current_label = None
                current_start = -1
                current_end = -1
                current_scores = []
                return

            avg_conf = sum(current_scores) / len(current_scores) if current_scores else 0.0
            span_text = text[current_start:current_end].strip()
            if span_text and avg_conf >= self.confidence_threshold:
                # Adjust span bounds if leading/trailing spaces were included
                raw_slice = text[current_start:current_end]
                l_diff = len(raw_slice) - len(raw_slice.lstrip())
                r_diff = len(raw_slice) - len(raw_slice.rstrip())
                adj_start = current_start + l_diff
                adj_end = current_end - r_diff
                if adj_end > adj_start:
                    entities.append(
                        Entity(
                            text=text[adj_start:adj_end],
                            normalized=text[adj_start:adj_end],
                            label=current_label,
                            start=adj_start,
                            end=adj_end,
                            confidence=round(float(avg_conf), 4),
                            source=source,
                        )
                    )
            current_label = None
            current_start = -1
            current_end = -1
            current_scores = []

        for tag_id, prob, (tok_start, tok_end) in zip(pred_ids, probs, offset_mapping):
            # Special tokens ([CLS], [SEP], <s>, </s>, padding) have (0, 0)
            if tok_start == 0 and tok_end == 0:
                flush()
                continue

            tag = self.id2label.get(int(tag_id), "O")
            if tag == "O":
                # If this token is an alphanumeric continuation subword of the active word, extend it
                if (
                    current_label is not None
                    and tok_start == current_end
                    and text[tok_start:tok_end].isalnum()
                ):
                    current_end = tok_end
                    continue
                flush()
                continue

            if "-" in tag:
                prefix, label = tag.split("-", 1)
            else:
                prefix, label = "B", tag

            if prefix == "B":
                flush()
                current_label = label
                current_start = tok_start
                current_end = tok_end
                current_scores = [float(prob)]
            elif prefix == "I":
                if current_label == label:
                    current_end = tok_end
                    current_scores.append(float(prob))
                else:
                    # Orphan I- tag starts a new span cleanly
                    flush()
                    current_label = label
                    current_start = tok_start
                    current_end = tok_end
                    current_scores = [float(prob)]

        flush()
        return entities
