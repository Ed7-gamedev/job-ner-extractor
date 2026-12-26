from __future__ import annotations

import re

# Configurable regex patterns grouped by category

SALARY_PATTERNS = [
    # Range with explicit currency symbol or code
    re.compile(
        r"(?i)(?:US\$|R\$|€|£|\$|AED)\s*[\d\.,]+(?:k|mil)?\s*(?:(?:per\s+|/\s*)(?:year|yr|month|mo|hour|hr|ano|m[êe]s|hora|h|a))?\s*(?:-|a|at[ée]|to|–|—)\s*(?:US\$|R\$|€|£|\$|AED)?\s*[\d\.,]+(?:k|mil)?\s*(?:(?:per\s+|/\s*)(?:year|yr|month|mo|hour|hr|ano|m[êe]s|hora|h|a))?\s*(?:BRL|USD|EUR|GBP|CAD|AED)?",
    ),
    # Range with k/mil multiplier
    re.compile(
        r"(?i)(?:US\$|R\$|€|£|\$|AED)?\s*[\d\.,]+(?:k|mil)\s*(?:(?:per\s+|/\s*)(?:year|yr|month|mo|hour|hr|ano|m[êe]s|hora|h|a))?\s*(?:-|a|at[ée]|to|–|—)\s*(?:US\$|R\$|€|£|\$|AED)?\s*[\d\.,]+(?:k|mil)?\s*(?:(?:per\s+|/\s*)(?:year|yr|month|mo|hour|hr|ano|m[êe]s|hora|h|a))?\s*(?:BRL|USD|EUR|GBP|CAD|AED)?",
    ),
    # Single value with currency symbol
    re.compile(
        r"(?i)(?:US\$|R\$|€|£|\$|AED)\s*[\d\.,]+(?:k|mil)?(?:\s*(?:per\s+|/\s*)(?:year|yr|month|mo|hour|hr|ano|m[êe]s|hora|h|a))?",
    ),
    # Single value followed by currency code
    re.compile(
        r"(?i)\b[\d\.,]+(?:k|mil)?\s*(?:BRL|USD|EUR|GBP|CAD|AED)\b(?:\s*(?:per\s+|/\s*)(?:year|yr|month|mo|hour|hr|ano|m[êe]s|hora|h|a))?",
    ),
]

CURRENCY_PATTERN = re.compile(r"\b(USD|EUR|GBP|BRL|CAD|AED|CHF)\b")

EXPERIENCE_PATTERNS = [
    re.compile(
        r"(?i)\b\d+(?:\s*[-–—a]\s*\d+)?\+?\s*(?:anos?|years?|yrs?|ans|años)(?:\s+(?:de\s+)?(?:experi[êe]ncia|experience|expérience|experiencia))?\b"
    ),
    re.compile(
        r"(?i)\b(?:experi[êe]ncia|experience|expérience|experiencia)\s*(?::|de|of)?\s*\d+(?:\s*[-–—a]\s*\d+)?\+?\s*(?:anos?|years?|yrs?|ans|años)\b"
    ),
]

EMAIL_PATTERN = re.compile(r"\b[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}\b")

PHONE_PATTERN = re.compile(
    r"(?<!\w)(?:\+\d{1,3}[\s\-]?)?(?:\(?\d{2,4}\)?[\s\-]?)\d{3,5}[\s\-]?\d{3,4}(?!\w)"
)

MONTH_NAMES = (
    r"January|February|March|April|May|June|July|August|September|October|November|December|"
    r"Janeiro|Fevereiro|Mar[çc]o|Abril|Maio|Junho|Julho|Agosto|Setembro|Outubro|Novembro|Dezembro|"
    r"Enero|Febrero|Marzo|Abril|Mayo|Junio|Julio|Agosto|Septiembre|Octubre|Noviembre|Diciembre|"
    r"Janvier|F[ée]vrier|Mars|Avril|Mai|Juin|Juillet|Ao[ûu]t|Septembre|Octobre|Novembre|D[ée]cembre"
)

DATE_PATTERNS = [
    re.compile(rf"(?i)\b(?:{MONTH_NAMES})\s+(?:de\s+)?\d{{4}}\b"),
    re.compile(rf"(?i)\b\d{{1,2}}\s+(?:de\s+)?(?:{MONTH_NAMES})\s+(?:de\s+)?\d{{4}}\b"),
    re.compile(r"\b\d{4}-\d{2}-\d{2}\b"),
    re.compile(r"\b\d{2}/\d{2}/\d{4}\b"),
]

WORK_MODEL_PATTERN = re.compile(
    r"(?i)\b(?:fully\s+remote|home\s+office|remoto|remote|h[íi]brido|hybrid|presencial|on-site|in-office|t[ée]l[ée]travail)\b"
)

CONTRACT_PATTERN = re.compile(
    r"(?i)\b(?:CLT|PJ|pessoa\s+jur[íi]dica|full-time|part-time|freelance|freela|indeterminado|determinado|CDI|CDD)\b"
)

ROLE_PHRASE_PATTERNS = [
    re.compile(
        r"(?i)\b(?:Junior|Jr\.?|Mid-Level|Mid|Senior|Sr\.?|S[êe]nior|Pleno|J[úu]nior|Lead|Principal|Staff|Chief|Head\s+of)\s+(?:[a-zA-Z0-9\+#\.]+\s+)?(?:Developer|Engineer|Architect|Manager|SRE|Designer|Analyst|Consultant|Scientist|Programmer|Desenvolvedor(?:a)?|Engenheiro(?:a)?)\b"
    ),
    re.compile(
        r"(?i)\b(?:[a-zA-Z0-9\+#\.]+\s+)(?:Developer|Engineer|Architect|Manager|SRE|Designer|Analyst|Consultant|Scientist|Programmer)\b"
    ),
    re.compile(r"(?i)\b(?:Tech|Team)\s+Lead\b"),
]
