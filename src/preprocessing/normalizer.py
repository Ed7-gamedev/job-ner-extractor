from __future__ import annotations

import unicodedata
from typing import List, Tuple

from src.preprocessing.offset_mapper import OffsetMapper

# Invisible/zero-width characters to strip without altering meaningful symbols
_INVISIBLE_CHARS = {
    "\u200b",  # zero-width space
    "\u200c",  # zero-width non-joiner
    "\u200d",  # zero-width joiner
    "\ufeff",  # BOM
    "\u00ad",  # soft hyphen
}

_CHAR_REPLACEMENTS = {
    "\u00a0": " ",  # non-breaking space
    "\u2018": "'",
    "\u2019": "'",
    "\u201c": '"',
    "\u201d": '"',
    "\u2013": "-",  # en dash -> keep or normalize? Keep en/em dash for salary ranges, only normalize NBSP & quotes
}


class TextNormalizer:
    """
    Normalizes whitespace and invisible characters while preserving relevant
    technical symbols (+, #, ., /, $, €, £, @) and exact original offsets.
    """

    def __init__(self, normalize_whitespace: bool = True, remove_control_chars: bool = True):
        self.normalize_whitespace = normalize_whitespace
        self.remove_control_chars = remove_control_chars

    def normalize(self, text: str) -> Tuple[str, OffsetMapper]:
        if not text:
            return "", OffsetMapper(
                original_text="",
                normalized_text="",
                norm_to_orig_start=[],
                norm_to_orig_end=[],
            )

        norm_chars: List[str] = []
        orig_starts: List[int] = []
        orig_ends: List[int] = []

        in_space_run = False
        has_non_space = False

        for idx, ch in enumerate(text):
            if ch in _INVISIBLE_CHARS:
                continue

            if self.remove_control_chars and unicodedata.category(ch) == "Cc" and ch not in ("\n", "\r", "\t"):
                continue

            # Map non-breaking spaces and smart quotes
            mapped = ch
            if ch == "\u00a0":
                mapped = " "
            elif ch in ("\u2018", "\u2019"):
                mapped = "'"
            elif ch in ("\u201c", "\u201d"):
                mapped = '"'

            if self.normalize_whitespace and mapped in (" ", "\t", "\r", "\n"):
                if not has_non_space:
                    # Skip leading whitespace
                    continue
                if mapped == "\n":
                    # Preserve single newline boundaries for section splitting; collapse spaces before/after
                    if norm_chars and norm_chars[-1] == " ":
                        norm_chars[-1] = "\n"
                        orig_starts[-1] = idx
                        orig_ends[-1] = idx + 1
                    elif not (norm_chars and norm_chars[-1] == "\n"):
                        norm_chars.append("\n")
                        orig_starts.append(idx)
                        orig_ends.append(idx + 1)
                    in_space_run = True
                else:
                    if not in_space_run:
                        norm_chars.append(" ")
                        orig_starts.append(idx)
                        orig_ends.append(idx + 1)
                        in_space_run = True
                continue

            has_non_space = True
            in_space_run = False
            norm_chars.append(mapped)
            orig_starts.append(idx)
            orig_ends.append(idx + 1)

        # Strip trailing whitespace
        while norm_chars and norm_chars[-1] in (" ", "\n"):
            norm_chars.pop()
            orig_starts.pop()
            orig_ends.pop()

        normalized_text = "".join(norm_chars)
        mapper = OffsetMapper(
            original_text=text,
            normalized_text=normalized_text,
            norm_to_orig_start=orig_starts,
            norm_to_orig_end=orig_ends,
        )
        return normalized_text, mapper
