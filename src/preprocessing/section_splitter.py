from __future__ import annotations

import re
from typing import Dict

_SECTION_PATTERNS = {
    "requirements": re.compile(
        r"^(?:requirements|qualifications|must have|requisitos|qualifica[çc][õo]es|o que buscamos|pr[ée]-requisitos|exig[êe]ncias|comp[ée]tences requises)\s*:?$",
        re.IGNORECASE,
    ),
    "nice_to_have": re.compile(
        r"^(?:nice to have|preferred|bonus|ser[ãa]o considerados diferenciais|diferenciais|desej[áa]vel|plus|atouts)\s*:?$",
        re.IGNORECASE,
    ),
    "responsibilities": re.compile(
        r"^(?:responsibilities|duties|what you will do|responsabilidades|atividades|atribui[çc][õo]es|funciones|missions)\s*:?$",
        re.IGNORECASE,
    ),
    "benefits": re.compile(
        r"^(?:benefits|perks|what we offer|oferecemos|benef[íi]cios|beneficios|avantages)\s*:?$",
        re.IGNORECASE,
    ),
    "about": re.compile(
        r"^(?:about us|about the role|descri[çc][ãa]o|sobre a empresa|sobre a vaga|acerca de|à propos)\s*:?$",
        re.IGNORECASE,
    ),
}


class SectionSplitter:
    """Identifies standard job description sections across PT, EN, ES, and FR."""

    def split(self, text: str) -> Dict[str, str]:
        if not text:
            return {}

        sections: Dict[str, list[str]] = {"header": []}
        current_section = "header"

        for raw_line in text.splitlines():
            line = raw_line.strip()
            if not line:
                continue

            matched_section = None
            clean_header = line.rstrip(":").strip()
            for sec_name, pattern in _SECTION_PATTERNS.items():
                if pattern.match(clean_header):
                    matched_section = sec_name
                    break

            if matched_section:
                current_section = matched_section
                sections.setdefault(current_section, [])
            else:
                sections.setdefault(current_section, []).append(line)

        return {k: "\n".join(v) for k, v in sections.items() if v}
