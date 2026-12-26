from __future__ import annotations

import re
from typing import List, Optional, Tuple

import numpy as np

from src.ontology.resolver import OntologyResolver
from src.ontology.schemas import OntologyEntry
from src.schemas.entities import Entity
from src.semantic.embeddings import EmbeddingProvider
from src.semantic.similarity import best_match, cosine_similarity_matrix

_STOPWORDS = {
    "de", "do", "da", "dos", "das", "em", "no", "na", "nos", "nas",
    "com", "para", "por", "e", "ou", "a", "o", "as", "os",
    "the", "of", "in", "and", "or", "with", "for", "to", "is", "are",
    "el", "la", "los", "las", "en", "con", "y", "un", "una",
    "dans", "pour", "avec", "et", "les", "des", "une",
}


class SemanticMatcher:
    """
    3-stage semantic matcher backed by the local Ontology:
      1. Exact matching
      2. Alias matching
      3. Embedding similarity (multilingual-e5-small) with threshold + ontology validation
    """

    def __init__(
        self,
        ontology_resolver: Optional[OntologyResolver] = None,
        embedding_provider: Optional[EmbeddingProvider] = None,
        model_name: str = EmbeddingProvider.DEFAULT_MODEL,
        threshold: float = 0.82,
        max_ngram: int = 3,
        local_files_only: bool = True,
    ):
        self.ontology = ontology_resolver or OntologyResolver()
        self.threshold = threshold
        self.max_ngram = max_ngram
        self.provider = embedding_provider or EmbeddingProvider(
            model_name_or_path=model_name,
            local_files_only=local_files_only,
        )
        self._corpus_entries: List[Tuple[str, OntologyEntry]] = []
        self._corpus_embeddings: Optional[np.ndarray] = None

    def _ensure_corpus(self) -> bool:
        if self._corpus_embeddings is not None:
            return True

        texts: List[str] = []
        entries: List[Tuple[str, OntologyEntry]] = []
        for entry in self.ontology.entries:
            for form in entry.all_surface_forms():
                texts.append(form)
                entries.append((form, entry))

        if not texts:
            return False

        embeddings = self.provider.encode(texts, is_query=False)
        if embeddings is None:
            return False

        self._corpus_entries = entries
        self._corpus_embeddings = embeddings
        return True

    @staticmethod
    def _extract_candidates(
        text: str,
        matched_spans: List[Tuple[int, int]],
        max_ngram: int = 3,
    ) -> List[Tuple[str, int, int]]:
        tokens = [(m.group(), m.start(), m.end()) for m in re.finditer(r"\b\w[\w\.\-/#+]*\b", text)]

        def is_covered(start: int, end: int) -> bool:
            return any(not (end <= ms or start >= me) for ms, me in matched_spans)

        candidates: List[Tuple[str, int, int]] = []
        n = len(tokens)
        for size in range(max_ngram, 0, -1):
            for i in range(n - size + 1):
                window = tokens[i : i + size]
                span_start = window[0][1]
                span_end = window[-1][2]
                phrase = " ".join(t[0] for t in window)
                words = phrase.split()
                if (
                    is_covered(span_start, span_end)
                    or len(phrase) < 2
                    or all(w.lower() in _STOPWORDS for w in words)
                ):
                    continue
                candidates.append((phrase, span_start, span_end))

        candidates.sort(key=lambda x: -(x[2] - x[1]))
        final: List[Tuple[str, int, int]] = []
        used = list(matched_spans)
        for phrase, s, e in candidates:
            if not any(not (e <= ms or s >= me) for ms, me in used):
                used.append((s, e))
                final.append((phrase, s, e))
        return final

    def extract(self, text: str, matched_spans: Optional[List[Tuple[int, int]]] = None) -> List[Entity]:
        if not text:
            return []

        matched_spans = list(matched_spans or [])
        candidates = self._extract_candidates(text, matched_spans, max_ngram=self.max_ngram)
        if not candidates:
            return []

        results: List[Entity] = []
        remaining: List[Tuple[str, int, int]] = []

        # Stages 1 & 2: Exact & Alias lookup via OntologyResolver
        for phrase, start, end in candidates:
            entry = self.ontology.resolve(phrase)
            if entry is not None:
                results.append(
                    Entity(
                        text=phrase,
                        normalized=entry.canonical_name,
                        label=entry.category,
                        parent_label=entry.parent_category,
                        start=start,
                        end=end,
                        confidence=0.95,
                        source="semantic",
                        ontology_id=entry.id,
                    )
                )
            else:
                remaining.append((phrase, start, end))

        # Stage 3: Embedding similarity (only if embedding model is available locally)
        embed_candidates = [c for c in remaining if len(c[0]) >= 3]
        if embed_candidates and self._ensure_corpus():
            query_vecs = self.provider.encode([c[0] for c in embed_candidates], is_query=True)
            if query_vecs is not None and self._corpus_embeddings is not None:
                sim_matrix = cosine_similarity_matrix(query_vecs, self._corpus_embeddings)
                for i, (phrase, start, end) in enumerate(embed_candidates):
                    idx, score = best_match(sim_matrix[i])
                    if score < self.threshold:
                        continue
                    _, entry = self._corpus_entries[idx]
                    results.append(
                        Entity(
                            text=phrase,
                            normalized=entry.canonical_name,
                            label=entry.category,
                            parent_label=entry.parent_category,
                            start=start,
                            end=end,
                            confidence=round(score, 4),
                            source="semantic",
                            ontology_id=entry.id,
                        )
                    )

        return results
