from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml

from src.schemas.entities import Entity


class EntityValidator:
    """Validates entity offsets, labels, and hierarchy against ner_labels.yaml."""

    def __init__(
        self,
        labels_config: Optional[Dict[str, Any]] = None,
        labels_path: str | Path = "config/ner_labels.yaml",
    ):
        if labels_config is not None:
            cfg = labels_config
        elif Path(labels_path).exists():
            with open(labels_path, "r", encoding="utf-8") as fh:
                cfg = yaml.safe_load(fh) or {}
        else:
            cfg = {}

        self.labels: Dict[str, Dict[str, Any]] = cfg.get("labels", {})
        self.legacy_map: Dict[str, str] = cfg.get("legacy_label_map", {})

    def validate(self, entities: List[Entity], original_text: str) -> List[Entity]:
        valid: List[Entity] = []
        text_len = len(original_text)

        for ent in entities:
            if ent.start < 0 or ent.end > text_len or ent.start >= ent.end:
                continue
            if not ent.text or not ent.text.strip():
                continue

            canonical_label = self.legacy_map.get(ent.label, ent.label)
            if self.labels and canonical_label not in self.labels:
                continue
            ent.label = canonical_label

            if self.labels and not ent.parent_label:
                ent.parent_label = self.labels[canonical_label].get("parent")

            valid.append(ent)

        return valid

    def structured_key_for(self, label: str) -> Optional[str]:
        if label in self.labels:
            return self.labels[label].get("structured_key")
        return label.lower() + "s"
