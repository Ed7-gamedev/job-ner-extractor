from __future__ import annotations

import re
from typing import Dict


_STOPWORDS: Dict[str, set[str]] = {
    "pt": {
        "de", "para", "com", "em", "uma", "um", "que", "não", "por", "como",
        "vaga", "experiência", "requisitos", "benefícios", "empresa", "desenvolvedor",
        "anos", "conhecimento", "diferenciais", "oferecemos", "trabalho", "equipe",
        "sênior", "pleno", "júnior", "salário", "híbrido", "remoto",
    },
    "en": {
        "the", "and", "with", "for", "that", "this", "from", "you", "are", "have",
        "experience", "requirements", "responsibilities", "benefits", "looking",
        "years", "skills", "team", "developer", "engineer", "salary", "remote",
        "hybrid", "preferred", "qualifications", "we", "our",
    },
    "es": {
        "de", "para", "con", "en", "una", "un", "que", "por", "como", "los", "las",
        "experiencia", "requisitos", "beneficios", "empresa", "desarrollador",
        "años", "conocimiento", "trabajo", "equipo", "salario", "remoto", "híbrido",
        "buscamos", "puesto", "funciones",
    },
    "fr": {
        "de", "pour", "avec", "dans", "une", "un", "que", "par", "comme", "les", "des",
        "expérience", "compétences", "avantages", "entreprise", "développeur",
        "ans", "connaissance", "travail", "équipe", "salaire", "télétravail",
        "recherchons", "poste", "missions",
    },
}


class LanguageDetector:
    """Offline lightweight multilingual language detector for job descriptions."""

    def detect(self, text: str) -> str:
        if not text or not text.strip():
            return "unknown"

        tokens = re.findall(r"[a-zA-ZÀ-ÿ]+", text.lower())
        if not tokens:
            return "unknown"

        scores: Dict[str, int] = {lang: 0 for lang in _STOPWORDS}
        for token in tokens:
            for lang, words in _STOPWORDS.items():
                if token in words:
                    scores[lang] += 1

        best_lang = max(scores, key=lambda k: scores[k])
        if scores[best_lang] > 0:
            return best_lang

        # Optional fallback to langdetect if installed
        try:
            from langdetect import detect  # type: ignore

            return str(detect(text))
        except Exception:
            return "unknown"
