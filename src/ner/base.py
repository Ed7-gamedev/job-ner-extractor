from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List

from src.schemas.entities import Entity


class BaseNER(ABC):
    """Common interface for all NER backends (Transformer, spaCy, etc.)."""

    name: str = "base"

    def is_available(self) -> bool:
        """Return True if the underlying model is loaded and ready for inference."""
        return True

    @abstractmethod
    def extract(self, text: str) -> List[Entity]:
        """Extract named entities from normalized text."""
        raise NotImplementedError
