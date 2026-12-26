from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from src.regex.patterns import CURRENCY_PATTERN, SALARY_PATTERNS
from src.schemas.entities import Entity


def _detect_currency(text: str) -> Optional[str]:
    upper = text.upper()
    if "R$" in upper or "BRL" in upper:
        return "BRL"
    if "US$" in upper or "USD" in upper:
        return "USD"
    if "€" in text or "EUR" in upper:
        return "EUR"
    if "£" in text or "GBP" in upper:
        return "GBP"
    if "CAD" in upper:
        return "CAD"
    if "AED" in upper:
        return "AED"
    if "$" in text:
        return "USD"
    return None


def _detect_period(text: str) -> Optional[str]:
    lower = text.lower()
    if any(tok in lower for tok in ("/month", "per month", "/mo", "/mês", "/mes", "mensal")):
        return "MONTH"
    if any(tok in lower for tok in ("/year", "per year", "/yr", "/ano", "/a", "anual")):
        return "YEAR"
    if any(tok in lower for tok in ("/hour", "per hour", "/hr", "/h", "/hora")):
        return "HOUR"
    return None


def _parse_number(raw: str) -> Optional[float]:
    token = raw.strip().lower()
    multiplier = 1.0
    if token.endswith("k") or token.endswith("mil"):
        multiplier = 1000.0
        token = re.sub(r"(k|mil)$", "", token)

    # Normalize 5,000 vs 5.000 vs 5.000,00 vs 5,000.00
    if "," in token and "." in token:
        if token.rfind(",") > token.rfind("."):
            token = token.replace(".", "").replace(",", ".")
        else:
            token = token.replace(",", "")
    elif "," in token:
        parts = token.split(",")
        if len(parts[-1]) == 3:
            token = token.replace(",", "")
        else:
            token = token.replace(",", ".")
    elif "." in token:
        parts = token.split(".")
        if len(parts[-1]) == 3:
            token = token.replace(".", "")

    try:
        val = float(token) * multiplier
        return int(val) if val.is_integer() else round(val, 2)
    except ValueError:
        return None


def normalize_salary(raw_text: str) -> Dict[str, Any]:
    """Normalize a salary string into structured value/range, currency, and period."""
    currency = _detect_currency(raw_text)
    period = _detect_period(raw_text)
    num_tokens = re.findall(r"\d[\d\.,]*(?:k|mil)?", raw_text, flags=re.IGNORECASE)
    values = [v for v in (_parse_number(t) for t in num_tokens) if v is not None]

    result: Dict[str, Any] = {"currency": currency, "period": period}
    if len(values) >= 2:
        result["min"] = values[0]
        result["max"] = values[1]
    elif len(values) == 1:
        result["value"] = values[0]
    else:
        result["raw"] = raw_text
    return result


class SalaryExtractor:
    """Deterministic extractor for SALARY and standalone CURRENCY entities."""

    def extract(self, text: str) -> List[Entity]:
        entities: List[Entity] = []
        used_spans: List[tuple[int, int]] = []

        for pattern in SALARY_PATTERNS:
            for match in pattern.finditer(text):
                start, end = match.start(), match.end()
                if any(not (end <= s or start >= e) for s, e in used_spans):
                    continue
                used_spans.append((start, end))
                raw = match.group().strip()
                entities.append(
                    Entity(
                        text=raw,
                        normalized=normalize_salary(raw),
                        label="SALARY",
                        start=start,
                        end=end,
                        confidence=1.0,
                        source="regex",
                    )
                )

        for match in CURRENCY_PATTERN.finditer(text):
            start, end = match.start(), match.end()
            if any(s <= start and end <= e for s, e in used_spans):
                continue
            raw = match.group()
            entities.append(
                Entity(
                    text=raw,
                    normalized=raw.upper(),
                    label="CURRENCY",
                    start=start,
                    end=end,
                    confidence=1.0,
                    source="regex",
                )
            )

        return entities
