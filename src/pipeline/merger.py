from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import yaml

from src.schemas.entities import Entity

_NESTABLE_CONTAINER_LABELS = {"ROLE", "CERTIFICATION", "EDUCATION"}
_NESTABLE_CHILD_LABELS = {
    "PROGRAMMING_LANGUAGE",
    "FRAMEWORK",
    "DATABASE",
    "CLOUD_PLATFORM",
    "TOOL",
    "SKILL",
}


class EntityMerger:
    """
    Merges entities from Regex, Transformer, spaCy, Ontology, and Semantic layers.
    Resolves duplicates and overlaps using configurable per-category source priorities,
    while optionally preserving valid nested entities (e.g., Python inside Senior Python Developer).
    """

    def __init__(
        self,
        priorities_config: Optional[Dict[str, Any]] = None,
        priorities_path: str | Path = "config/priorities.yaml",
        allow_nested_entities: bool = True,
    ):
        self.allow_nested_entities = allow_nested_entities
        if priorities_config is not None:
            cfg = priorities_config
        elif Path(priorities_path).exists():
            with open(priorities_path, "r", encoding="utf-8") as fh:
                cfg = yaml.safe_load(fh) or {}
        else:
            cfg = {}

        self.category_priorities: Dict[str, List[str]] = cfg.get("category_priorities", {})
        self.default_source_priority: List[str] = cfg.get(
            "default_source_priority",
            ["regex", "transformer", "ontology", "semantic", "spacy"],
        )
        self.category_weights: Dict[str, int] = cfg.get("category_weights", {})

    def _source_rank(self, label: str, source: str) -> int:
        order = self.category_priorities.get(label, self.default_source_priority)
        if source in order:
            return len(order) - order.index(source)
        return 0

    def _score_entity(self, ent: Entity) -> Tuple[int, int, float, int]:
        """Higher tuple wins."""
        cat_weight = self.category_weights.get(ent.label, 50)
        src_rank = self._source_rank(ent.label, ent.source)
        span_len = ent.end - ent.start
        return (src_rank, cat_weight, float(ent.confidence), span_len)

    @staticmethod
    def _overlaps(a: Entity, b: Entity) -> bool:
        return not (a.end <= b.start or a.start >= b.end)

    def _is_allowed_nested(self, outer: Entity, inner: Entity) -> bool:
        if not self.allow_nested_entities:
            return False
        if outer.start == inner.start and outer.end == inner.end:
            return False
        is_contained = outer.start <= inner.start and inner.end <= outer.end
        if not is_contained:
            return False
        return (
            outer.label in _NESTABLE_CONTAINER_LABELS
            and inner.label in _NESTABLE_CHILD_LABELS
        )

    def merge(self, entities: List[Entity]) -> List[Entity]:
        if not entities:
            return []

        # Sort by start ascending, then longer span first
        sorted_ents = sorted(entities, key=lambda e: (e.start, -(e.end - e.start)))
        resolved: List[Entity] = []

        for candidate in sorted_ents:
            replaced_or_dropped = False

            for idx, existing in enumerate(resolved):
                if not self._overlaps(candidate, existing):
                    continue

                # Allow valid nested pairs (e.g. "Python" inside "Senior Python Developer")
                if self._is_allowed_nested(existing, candidate) or self._is_allowed_nested(
                    candidate, existing
                ):
                    continue

                # Same category or non-nestable overlap: pick stronger entity
                cand_score = self._score_entity(candidate)
                exist_score = self._score_entity(existing)

                # If different categories, compare category weight first, then source rank
                if candidate.label != existing.label:
                    cand_key = (
                        self.category_weights.get(candidate.label, 50),
                        self._source_rank(candidate.label, candidate.source),
                        float(candidate.confidence),
                        candidate.end - candidate.start,
                    )
                    exist_key = (
                        self.category_weights.get(existing.label, 50),
                        self._source_rank(existing.label, existing.source),
                        float(existing.confidence),
                        existing.end - existing.start,
                    )
                    if cand_key > exist_key:
                        resolved[idx] = candidate
                    replaced_or_dropped = True
                    break

                if cand_score > exist_score:
                    resolved[idx] = candidate
                replaced_or_dropped = True
                break

            if not replaced_or_dropped:
                resolved.append(candidate)

        return sorted(resolved, key=lambda e: (e.start, e.end))
