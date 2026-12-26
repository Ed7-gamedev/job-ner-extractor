from __future__ import annotations

from typing import List

from src.regex.patterns import DATE_PATTERNS
from src.schemas.entities import Entity


class DateExtractor:
    """Deterministic extractor for DATE entities."""

    def extract(self, text: str) -> List[Entity]:
        entities: List[Entity] = []
        used_spans: List[tuple[int, int]] = []

        for pattern in DATE_PATTERNS:
            for match in pattern.finditer(text):
                start, end = match.start(), match.end()
                if any(not (end <= s or start >= e) for s, e in used_spans):
                    continue
                used_spans.append((start, end))
                raw = match.group().strip()
                entities.append(
                    Entity(
                        text=raw,
                        normalized=raw,
                        label="DATE",
                        start=start,
                        end=end,
                        confidence=1.0,
                        source="regex",
                    )
                )

        return entities
