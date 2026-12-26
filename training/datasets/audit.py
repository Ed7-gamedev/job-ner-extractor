from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List

from src.preprocessing.language_detector import LanguageDetector


def audit_dataset(dataset_path: str | Path) -> Dict[str, Any]:
    """Audit a job NER dataset for offset integrity, label balance, language mix, and duplicates."""
    path = Path(dataset_path)
    with open(path, "r", encoding="utf-8") as fh:
        data: List[Dict[str, Any]] = json.load(fh)

    detector = LanguageDetector()
    label_counts: Counter[str] = Counter()
    lang_counts: Counter[str] = Counter()
    text_hashes: Counter[str] = Counter()

    invalid_offsets = 0
    whitespace_padded_spans = 0
    total_entities = 0
    empty_jobs = 0

    for item in data:
        text = item.get("text", "")
        entities = item.get("entities", [])
        if not text.strip():
            empty_jobs += 1
            continue

        lang_counts[detector.detect(text)] += 1
        norm_sig = hashlib.sha256(" ".join(text.lower().split()).encode("utf-8")).hexdigest()
        text_hashes[norm_sig] += 1

        for start, end, label in entities:
            total_entities += 1
            label_counts[label] += 1
            if start < 0 or end > len(text) or start >= end:
                invalid_offsets += 1
                continue
            span = text[start:end]
            if span != span.strip():
                whitespace_padded_spans += 1

    duplicate_jobs = sum(count - 1 for count in text_hashes.values() if count > 1)

    return {
        "file": str(path),
        "total_jobs": len(data),
        "empty_jobs": empty_jobs,
        "duplicate_jobs": duplicate_jobs,
        "total_entities": total_entities,
        "invalid_offsets": invalid_offsets,
        "whitespace_padded_spans": whitespace_padded_spans,
        "languages": dict(lang_counts.most_common()),
        "labels": dict(label_counts.most_common()),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Audit NER dataset quality")
    parser.add_argument("--input", default="dataset.json", help="Path to dataset JSON")
    args = parser.parse_args()
    report = audit_dataset(args.input)
    print(json.dumps(report, indent=2, ensure_ascii=False))
