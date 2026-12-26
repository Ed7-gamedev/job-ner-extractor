from __future__ import annotations

import math
from typing import Dict

from src.schemas.entities import Entity


class ConfidenceCalibrator:
    """
    Calibrates raw extraction scores so scores across heterogeneous
    sources are comparable and bounded in [0.0, 1.0].
    Note: Calibrated scores are heuristics, not true posterior probabilities.
    """

    def __init__(self, temperature: float = 1.15, source_ceilings: Dict[str, float] | None = None):
        self.temperature = max(0.1, temperature)
        self.source_ceilings = source_ceilings or {
            "regex": 1.0,
            "ontology": 0.98,
            "transformer": 0.99,
            "semantic": 0.95,
            "spacy": 0.88,
        }

    def calibrate(self, entity: Entity) -> Entity:
        raw = max(0.0, min(1.0, float(entity.confidence)))
        if entity.source == "transformer" and 0.0 < raw < 1.0:
            # Mild temperature-scaled logit dampening to avoid overconfidence
            logit = math.log(raw / (1.0 - raw))
            scaled = 1.0 / (1.0 + math.exp(-logit / self.temperature))
            raw = scaled

        ceiling = self.source_ceilings.get(entity.source, 1.0)
        entity.confidence = round(min(raw, ceiling), 4)
        return entity
