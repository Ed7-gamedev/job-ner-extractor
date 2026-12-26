from __future__ import annotations

import re
from typing import Any, Dict, List

from src.regex.patterns import EXPERIENCE_PATTERNS
from src.schemas.entities import Entity


def normalize_experience(raw_text: str) -> Dict[str, Any]:
    nums = [int(n) for n in re.findall(r"\d+", raw_text)]
    if len(nums) >= 2:
        return {"min": nums[0], "max": nums[1], "unit": "years"}
    if len(nums) == 1:
        return {"value": nums[0], "min": nums[0], "max": None, "unit": "years"}
    return {"value": None, "unit": "years"}


class ExperienceExtractor:
    """Deterministic extractor for EXPERIENCE durations."""

    def extract(self, text: str) -> List[Entity]:
        entities: List[Entity] = []
        used_spans: List[tuple[int, int]] = []

        for pattern in EXPERIENCE_PATTERNS:
            for match in pattern.finditer(text):
                start, end = match.start(), match.end()
                if any(not (end <= s or start >= e) for s, e in used_spans):
                    continue
                used_spans.append((start, end))
                raw = match.group().strip()
                entities.append(
                    Entity(
                        text=raw,
                        normalized=normalize_experience(raw),
                        label="EXPERIENCE",
                        start=start,
                        end=end,
                        confidence=1.0,
                        source="regex",
                    )
                )

        return entities
