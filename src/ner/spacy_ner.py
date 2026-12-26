from __future__ import annotations

import logging
from pathlib import Path
from typing import Dict, List, Optional

from src.ner.base import BaseNER
from src.schemas.entities import Entity

logger = logging.getLogger("SPACY_NER")

_LEGACY_LABEL_MAP: Dict[str, str] = {
    "CARGO": "ROLE",
    "CARGO_PHRASE": "ROLE",
    "CLOUD": "CLOUD_PLATFORM",
    "CONCEPT": "SKILL",
    "LANGUAGE": "SKILL",
}


class SpacyNER(BaseNER):
    """spaCy NER extractor implementing BaseNER with graceful degradation."""

    name = "spacy"

    def __init__(self, model_path: str | Path | None = None):
        if model_path is None:
            model_path = Path(__file__).resolve().parents[2] / "models" / "ner" / "model-best"
        self.model_path = Path(model_path)
        self.nlp = None
        self._load()

    def _load(self) -> None:
        try:
            import spacy  # type: ignore
        except ImportError:
            logger.info("spaCy is not installed; SpacyNER will remain inactive.")
            return

        if self.model_path.exists():
            try:
                self.nlp = spacy.load(str(self.model_path))
                return
            except Exception as exc:
                logger.warning("Could not load spaCy model at %s: %s", self.model_path, exc)

        logger.info("spaCy model not found at %s; SpacyNER inactive.", self.model_path)

    def is_available(self) -> bool:
        return self.nlp is not None

    def extract(self, text: str) -> List[Entity]:
        if not self.nlp or not text:
            return []

        doc = self.nlp(text)
        entities: List[Entity] = []
        for ent in doc.ents:
            if len(ent.text.split()) > 5:
                continue
            mapped_label = _LEGACY_LABEL_MAP.get(ent.label_, ent.label_)
            entities.append(
                Entity(
                    text=ent.text,
                    normalized=ent.text,
                    label=mapped_label,
                    start=ent.start_char,
                    end=ent.end_char,
                    confidence=0.80,
                    source="spacy",
                )
            )
        return entities
