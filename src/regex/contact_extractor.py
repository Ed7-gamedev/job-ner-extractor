from __future__ import annotations

import re
from typing import List

from src.regex.patterns import EMAIL_PATTERN, PHONE_PATTERN
from src.schemas.entities import Entity


class ContactExtractor:
    """Deterministic extractor for EMAIL and PHONE entities."""

    def extract(self, text: str) -> List[Entity]:
        entities: List[Entity] = []

        for match in EMAIL_PATTERN.finditer(text):
            raw = match.group()
            entities.append(
                Entity(
                    text=raw,
                    normalized=raw.lower(),
                    label="EMAIL",
                    start=match.start(),
                    end=match.end(),
                    confidence=1.0,
                    source="regex",
                )
            )

        for match in PHONE_PATTERN.finditer(text):
            raw = match.group().strip()
            digits = re.sub(r"\D", "", raw)
            # Require at least 8 digits to avoid false positives on years/ranges
            if len(digits) < 8 or len(digits) > 15:
                continue
            entities.append(
                Entity(
                    text=raw,
                    normalized=raw,
                    label="PHONE",
                    start=match.start(),
                    end=match.end(),
                    confidence=1.0,
                    source="regex",
                )
            )

        return entities
