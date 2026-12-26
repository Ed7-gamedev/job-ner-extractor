from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

from src.ontology.schemas import OntologyEntry


class OntologyLoader:
    """Loads all structured JSON ontology files from a directory."""

    def __init__(self, data_dir: str | Path | None = None):
        if data_dir is None:
            data_dir = Path(__file__).parent / "data"
        self.data_dir = Path(data_dir)

    def load(self) -> List[OntologyEntry]:
        entries: List[OntologyEntry] = []
        if not self.data_dir.exists():
            return entries

        for json_file in sorted(self.data_dir.glob("*.json")):
            with open(json_file, "r", encoding="utf-8") as fh:
                raw_items = json.load(fh)
            for item in raw_items:
                entries.append(OntologyEntry(**item))
        return entries

    def build_lookup(self, entries: List[OntologyEntry]) -> Dict[str, OntologyEntry]:
        """Map lowercase surface forms (canonical + aliases + multilingual) to OntologyEntry."""
        lookup: Dict[str, OntologyEntry] = {}
        for entry in entries:
            for form in entry.all_surface_forms():
                lookup.setdefault(form.lower(), entry)
        return lookup
