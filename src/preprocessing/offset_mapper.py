from __future__ import annotations

from dataclasses import dataclass
from typing import List, Tuple


@dataclass
class OffsetMapper:
    """Maps character spans in normalized text back to original text offsets."""

    original_text: str
    normalized_text: str
    norm_to_orig_start: List[int]
    norm_to_orig_end: List[int]

    def map_span(self, norm_start: int, norm_end: int) -> Tuple[int, int]:
        """Map a [norm_start, norm_end) span to [orig_start, orig_end)."""
        if not self.normalized_text or norm_start >= norm_end:
            return (0, 0)

        safe_start = max(0, min(norm_start, len(self.normalized_text) - 1))
        safe_end = max(safe_start + 1, min(norm_end, len(self.normalized_text)))

        orig_start = self.norm_to_orig_start[safe_start]
        orig_end = self.norm_to_orig_end[safe_end - 1]
        return (orig_start, orig_end)

    def original_slice(self, norm_start: int, norm_end: int) -> str:
        """Return the exact substring from the original text for a normalized span."""
        orig_start, orig_end = self.map_span(norm_start, norm_end)
        return self.original_text[orig_start:orig_end]
