from __future__ import annotations

from typing import Any, Dict, Optional
from pydantic import BaseModel, Field


class Entity(BaseModel):
    """Unified entity representation across all extraction layers."""

    text: str
    normalized: Any
    label: str
    start: int
    end: int
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    source: str
    parent_label: Optional[str] = None
    ontology_id: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)

    def to_output_dict(self) -> Dict[str, Any]:
        """Serialize entity to the clean v2 JSON format."""
        payload: Dict[str, Any] = {
            "text": self.text,
            "normalized": self.normalized,
            "label": self.label,
            "start": self.start,
            "end": self.end,
            "confidence": round(float(self.confidence), 4),
            "source": self.source,
        }
        if self.parent_label:
            payload["parent_label"] = self.parent_label
        if self.ontology_id:
            payload["ontology_id"] = self.ontology_id
        if self.metadata:
            payload["metadata"] = self.metadata
        return payload
