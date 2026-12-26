from __future__ import annotations

from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class OntologyEntry(BaseModel):
    """Represents a canonical concept in the local multilingual ontology."""

    id: str
    canonical_name: str
    category: str
    parent_category: Optional[str] = None
    aliases: List[str] = Field(default_factory=list)
    languages: Dict[str, List[str]] = Field(default_factory=dict)

    def all_surface_forms(self) -> List[str]:
        forms: List[str] = [self.canonical_name]
        forms.extend(self.aliases)
        for lang_terms in self.languages.values():
            forms.extend(lang_terms)
        # Preserve order while deduplicating case-insensitively
        seen: set[str] = set()
        unique: List[str] = []
        for form in forms:
            key = form.strip().lower()
            if key and key not in seen:
                seen.add(key)
                unique.append(form.strip())
        return unique
