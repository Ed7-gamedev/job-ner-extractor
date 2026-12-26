"""
SemanticMatcher — Multilingual semantic search layer.

Works as a FALLBACK after SkillMatcher (Regex).
Only kicks in for candidates that the dictionary didn't capture.

Model: paraphrase-multilingual-MiniLM-L12-v2
  - 50+ native languages
  - ~450MB
  - ~30-60ms per text on CPU (acceptable)
  - Automatic download via HuggingFace Hub on first execution
"""

import re
import numpy as np
from typing import List, Dict, Tuple

from src.ontology.knowledge_base import ONTOLOGY
from src.ontology.multilingual_aliases import MULTILINGUAL_ALIASES


class SemanticMatcher:
    MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"

    def __init__(self, threshold: float = 0.82):
        self.threshold = threshold
        self._model = None
        self._corpus_embeddings = None
        self._corpus: List[Tuple[str, str, str]] = []  # (texto_raw, label, canonical)

    # ------------------------------------------------------------------ #
    #  Lazy Loading — model is only loaded into memory when needed          #
    # ------------------------------------------------------------------ #
    def _load(self):
        if self._model is not None:
            return
        from sentence_transformers import SentenceTransformer
        print(f"[SemanticMatcher] Carregando {self.MODEL_NAME} (primeira vez pode demorar)...")
        self._model = SentenceTransformer(self.MODEL_NAME)
        self._build_corpus()
        print(f"[SemanticMatcher] Pronto. {len(self._corpus)} termos indexados.")

    def _build_corpus(self):
        """Pre-computes embeddings for the entire vocabulary (Ontology + multilingual aliases)."""
        corpus_texts = []
        self._corpus = []

        # 1. Terms from the main Ontology
        for label, terms in ONTOLOGY.items():
            for term in terms:
                corpus_texts.append(term)
                self._corpus.append((term, label, term))

        # 2. Multilingual aliases (map to canonical)
        for label, alias_map in MULTILINGUAL_ALIASES.items():
            for alias, canonical in alias_map.items():
                corpus_texts.append(alias)
                self._corpus.append((alias, label, canonical))

        # Encodes everything at once (efficient)
        self._corpus_embeddings = self._model.encode(
            corpus_texts,
            convert_to_tensor=True,
            show_progress_bar=False,
            batch_size=64,
        )

    # ------------------------------------------------------------------ #
    #  Candidate Extraction — n-grams not covered by SkillMatcher        #
    # ------------------------------------------------------------------ #
    @staticmethod
    def _extract_candidates(text: str, matched_spans: List[Tuple[int, int]]) -> List[Tuple[str, int, int]]:
        """
        Extracts text bigrams and trigrams NOT covered
        by previous matchers. Ignores pure stopwords and punctuation.
        """
        STOPWORDS = {
            "de", "do", "da", "dos", "das", "em", "no", "na", "nos", "nas",
            "com", "para", "por", "e", "ou", "a", "o", "as", "os",
            "the", "of", "in", "and", "or", "with", "for",
            "el", "la", "los", "las", "en", "con", "y", "o",
            "um", "uma", "uns", "umas", "que", "se", "ao", "à",
        }

        # Tokenizes preserving positions
        tokens = [(m.group(), m.start(), m.end())
                  for m in re.finditer(r'\b\w[\w\.\-/#+]*\b', text)]

        def is_covered(start, end):
            return any(ms <= start and end <= me for ms, me in matched_spans)

        candidates = []
        n = len(tokens)

        for size in (3, 2, 1):  # Trigrams first (greedy)
            for i in range(n - size + 1):
                window = tokens[i:i + size]
                span_start = window[0][1]
                span_end = window[-1][2]
                phrase = " ".join(t[0] for t in window)

                # Ignore if covered, too short, or a pure stopword
                words = phrase.split()
                if (is_covered(span_start, span_end)
                        or len(phrase) < 3
                        or all(w.lower() in STOPWORDS for w in words)):
                    continue

                candidates.append((phrase, span_start, span_end))

        # Remove overlapping candidates (prioritizes larger ones)
        candidates.sort(key=lambda x: -(x[2] - x[1]))
        final = []
        used_spans = list(matched_spans)
        for phrase, s, e in candidates:
            if not is_covered(s, e):
                used_spans.append((s, e))
                final.append((phrase, s, e))

        return final

    # ------------------------------------------------------------------ #
    #  Public Interface                                                   #
    # ------------------------------------------------------------------ #
    def extract(self, text: str, matched_spans: List[Tuple[int, int]] = None) -> List[Dict]:
        """
        Searches for entities in the text that were not captured by previous matchers.

        Args:
            text: Full text of the job description.
            matched_spans: List of (start, end) of already found entities.

        Returns:
            List of dicts in the standard pipeline format.
        """
        self._load()

        matched_spans = matched_spans or []
        candidates = self._extract_candidates(text, matched_spans)
        if not candidates:
            return []

        from sentence_transformers import util

        phrases = [c[0] for c in candidates]
        query_embeddings = self._model.encode(
            phrases,
            convert_to_tensor=True,
            show_progress_bar=False,
        )

        cos_scores = util.cos_sim(query_embeddings, self._corpus_embeddings).cpu().numpy()

        results = []
        for i, (phrase, start, end) in enumerate(candidates):
            best_idx = int(cos_scores[i].argmax())
            best_score = float(cos_scores[i][best_idx])

            if best_score < self.threshold:
                continue

            raw_text, label, canonical = self._corpus[best_idx]

            # Ignore if the match is trivially equal to the text itself
            if phrase.lower() == canonical.lower():
                continue

            results.append({
                "start": start,
                "end": end,
                "label": label,
                "text": phrase,
                "normalized_text": canonical,
                "source": "semantic",
                "confidence": round(best_score, 3),
            })

        return results
