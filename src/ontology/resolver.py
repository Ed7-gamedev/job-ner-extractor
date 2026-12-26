from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from src.ontology.loader import OntologyLoader
from src.ontology.schemas import OntologyEntry
from src.schemas.entities import Entity

_STRICT_CASE_TERMS = {"R", "C", "Go"}


class OntologyResolver:
    """
    Resolves raw entity text to canonical ontology entries and performs
    fast greedy exact/alias matching over normalized text.
    """

    def __init__(self, data_dir: str | Path | None = None):
        loader = OntologyLoader(data_dir=data_dir)
        self.entries: List[OntologyEntry] = loader.load()
        self.lookup: Dict[str, OntologyEntry] = loader.build_lookup(self.entries)

        # Build sorted (surface_form, entry) pairs longest-first for greedy matching
        pairs: List[Tuple[str, OntologyEntry]] = []
        for entry in self.entries:
            for form in entry.all_surface_forms():
                pairs.append((form, entry))
        self._sorted_forms = sorted(pairs, key=lambda item: -len(item[0]))

    def resolve(self, text: str) -> Optional[OntologyEntry]:
        """Look up an exact or alias match in the ontology."""
        if not text:
            return None
        return self.lookup.get(text.strip().lower())

    def enrich_entity(self, entity: Entity) -> Entity:
        """Attach canonical name, ontology_id, and parent_label if known."""
        entry = self.resolve(entity.text)
        if not entry and isinstance(entity.normalized, str):
            entry = self.resolve(entity.normalized)

        if entry:
            entity.normalized = entry.canonical_name
            entity.ontology_id = entry.id
            if entry.parent_category and not entity.parent_label:
                entity.parent_label = entry.parent_category
        return entity

    def extract(self, text: str) -> List[Entity]:
        """Greedy exact + multilingual alias extraction from text."""
        if not text:
            return []

        entities: List[Entity] = []
        matched_spans: List[Tuple[int, int]] = []

        for form, entry in self._sorted_forms:
            flags = 0 if form in _STRICT_CASE_TERMS else re.IGNORECASE
            pattern = re.compile(r"(?<![\w])" + re.escape(form) + r"(?![\w])", flags)

            for match in pattern.finditer(text):
                start, end = match.start(), match.end()
                if any(s <= start < e or s < end <= e for s, e in matched_spans):
                    continue
                matched_spans.append((start, end))
                entities.append(
                    Entity(
                        text=match.group(),
                        normalized=entry.canonical_name,
                        label=entry.category,
                        parent_label=entry.parent_category,
                        start=start,
                        end=end,
                        confidence=0.98,
                        source="ontology",
                        ontology_id=entry.id,
                    )
                )

        return entities
