from __future__ import annotations

import json
import random
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

import yaml


def load_label_config(labels_path: str | Path = "config/ner_labels.yaml") -> Tuple[Dict[str, int], Dict[str, str]]:
    with open(labels_path, "r", encoding="utf-8") as fh:
        cfg = yaml.safe_load(fh) or {}
    bio_labels: List[str] = cfg.get("bio_labels", ["O"])
    label2id = {label: idx for idx, label in enumerate(bio_labels)}
    legacy_map: Dict[str, str] = cfg.get("legacy_label_map", {})
    return label2id, legacy_map


def align_char_spans_to_bio(
    text: str,
    entities: Sequence[Tuple[int, int, str]],
    tokenizer: Any,
    label2id: Dict[str, int],
    legacy_map: Dict[str, str] | None = None,
    max_length: int = 256,
) -> Dict[str, Any]:
    """
    Convert character-level (start, end, label) annotations to subword-aligned BIO IDs.
    Special tokens and continuation subwords receive -100 so CrossEntropyLoss ignores them.
    """
    legacy_map = legacy_map or {}
    encoded = tokenizer(
        text,
        return_offsets_mapping=True,
        truncation=True,
        max_length=max_length,
    )
    offsets: List[Tuple[int, int]] = encoded["offset_mapping"]
    word_ids = encoded.word_ids()

    # Normalize and sort spans
    norm_spans: List[Tuple[int, int, str]] = []
    for start, end, raw_label in entities:
        label = legacy_map.get(raw_label, raw_label)
        if f"B-{label}" in label2id:
            norm_spans.append((start, end, label))
    norm_spans.sort(key=lambda x: (x[0], -(x[1] - x[0])))

    aligned_labels: List[int] = []
    active_span_idx: int | None = None
    prev_word_id: int | None = None

    for (tok_start, tok_end), word_id in zip(offsets, word_ids):
        # Special tokens have (0, 0) or word_id is None
        if word_id is None or (tok_start == 0 and tok_end == 0):
            aligned_labels.append(-100)
            active_span_idx = None
            prev_word_id = None
            continue

        matched_idx = None
        for idx, (s, e, _) in enumerate(norm_spans):
            # Token overlaps with entity span
            if tok_start < e and tok_end > s:
                matched_idx = idx
                break

        if matched_idx is None:
            aligned_labels.append(label2id["O"])
            active_span_idx = None
        else:
            _, _, label = norm_spans[matched_idx]
            if matched_idx != active_span_idx:
                aligned_labels.append(label2id[f"B-{label}"])
                active_span_idx = matched_idx
            elif word_id != prev_word_id:
                # Subsequent word inside a multi-word entity gets I-<LABEL>
                aligned_labels.append(label2id[f"I-{label}"])
            else:
                # Continuation subword of the same word gets -100
                aligned_labels.append(-100)

        prev_word_id = word_id

    encoded["labels"] = aligned_labels
    return encoded


def split_by_job_description(
    data: List[Dict[str, Any]],
    train_ratio: float = 0.8,
    val_ratio: float = 0.1,
    seed: int = 42,
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Split dataset at the job-description level to prevent near-duplicate leakage."""
    rng = random.Random(seed)
    items = list(data)
    rng.shuffle(items)

    n = len(items)
    n_train = int(n * train_ratio)
    n_val = int(n * val_ratio)
    return items[:n_train], items[n_train : n_train + n_val], items[n_train + n_val :]


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Split dataset into train/val/test without leakage")
    parser.add_argument("--input", default="dataset.json")
    parser.add_argument("--out-dir", default="training/datasets/splits")
    args = parser.parse_args()

    with open(args.input, "r", encoding="utf-8") as fh:
        raw_data = json.load(fh)

    train, val, test = split_by_job_description(raw_data)
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for name, subset in [("train.json", train), ("val.json", val), ("test.json", test)]:
        with open(out / name, "w", encoding="utf-8") as fh:
            json.dump(subset, fh, ensure_ascii=False, indent=2)
    print(f"Saved splits to {out}: train={len(train)}, val={len(val)}, test={len(test)}")
