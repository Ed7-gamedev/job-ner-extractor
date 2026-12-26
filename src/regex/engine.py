from __future__ import annotations

from typing import List

from src.regex.contact_extractor import ContactExtractor
from src.regex.date_extractor import DateExtractor
from src.regex.experience_extractor import ExperienceExtractor
from src.regex.patterns import CONTRACT_PATTERN, ROLE_PHRASE_PATTERNS, WORK_MODEL_PATTERN
from src.regex.salary_extractor import SalaryExtractor
from src.schemas.entities import Entity

_WORK_MODEL_NORMALIZE = {
    "home office": "Remoto",
    "remote": "Remoto",
    "fully remote": "Remoto",
    "remoto": "Remoto",
    "télétravail": "Remoto",
    "híbrido": "Híbrido",
    "hibrido": "Híbrido",
    "hybrid": "Híbrido",
    "presencial": "Presencial",
    "on-site": "Presencial",
    "in-office": "Presencial",
}


class RegexEngine:
    """Coordinates all deterministic regex extractors."""

    def __init__(self, extract_cargo_phrases: bool = True):
        self.extract_cargo_phrases = extract_cargo_phrases
        self.salary_extractor = SalaryExtractor()
        self.experience_extractor = ExperienceExtractor()
        self.contact_extractor = ContactExtractor()
        self.date_extractor = DateExtractor()

    def extract(self, text: str) -> List[Entity]:
        entities: List[Entity] = []
        entities.extend(self.salary_extractor.extract(text))
        entities.extend(self.experience_extractor.extract(text))
        entities.extend(self.contact_extractor.extract(text))
        entities.extend(self.date_extractor.extract(text))

        for match in WORK_MODEL_PATTERN.finditer(text):
            raw = match.group().strip()
            norm = _WORK_MODEL_NORMALIZE.get(raw.lower(), raw.capitalize())
            entities.append(
                Entity(
                    text=raw,
                    normalized=norm,
                    label="WORK_MODEL",
                    start=match.start(),
                    end=match.end(),
                    confidence=1.0,
                    source="regex",
                )
            )

        for match in CONTRACT_PATTERN.finditer(text):
            raw = match.group().strip()
            entities.append(
                Entity(
                    text=raw,
                    normalized=raw.upper() if len(raw) <= 3 else raw.title(),
                    label="CONTRACT",
                    start=match.start(),
                    end=match.end(),
                    confidence=1.0,
                    source="regex",
                )
            )

        if self.extract_cargo_phrases:
            for pattern in ROLE_PHRASE_PATTERNS:
                for match in pattern.finditer(text):
                    raw = match.group().strip()
                    if raw.lower().startswith("to "):
                        continue
                    entities.append(
                        Entity(
                            text=raw,
                            normalized=raw,
                            label="ROLE",
                            start=match.start(),
                            end=match.end(),
                            confidence=0.90,
                            source="regex",
                        )
                    )

        return entities
