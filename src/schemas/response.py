from __future__ import annotations

from typing import Any, Dict, List
from pydantic import BaseModel, Field


class ExtractionResponse(BaseModel):
    """Unified output schema for Job NER Extractor 2.0."""

    language: str = "unknown"
    entities: List[Dict[str, Any]] = Field(default_factory=list)
    structured: Dict[str, List[Any]] = Field(default_factory=dict)
    sections: Dict[str, str] = Field(default_factory=dict)
    metadata: Dict[str, Any] = Field(default_factory=dict)
