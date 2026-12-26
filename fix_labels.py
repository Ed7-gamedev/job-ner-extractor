import json
import re
from collections import defaultdict
from difflib import get_close_matches

from knowledge_base import ONTOLOGY, ACTION_VERBS


# =========================================================
# CONFIG
# =========================================================

INPUT_DATASET = "dataset_example.json"
OUTPUT_DATASET = "dataset_corrected.json"

SIMILARITY_CUTOFF = 0.82


# =========================================================
# NORMALIZAÇÃO
# =========================================================

def normalize(text):
    text = text.lower().strip()

    text = re.sub(r"\s+", " ", text)

    return text


# =========================================================
# FLATTEN DA ONTOLOGY
# =========================================================

KB_INDEX = {}

for label, values in ONTOLOGY.items():

    for value in values:

        normalized = normalize(value)

        KB_INDEX[normalized] = label


ALL_TERMS = list(KB_INDEX.keys())


# =========================================================
# MATCH SEMÂNTICO SIMPLES
# =========================================================

def find_best_match(entity_text):

    normalized = normalize(entity_text)

    # match exato
    if normalized in KB_INDEX:
        return normalized, KB_INDEX[normalized], 1.0

    # fuzzy match
    matches = get_close_matches(
        normalized,
        ALL_TERMS,
        n=1,
        cutoff=SIMILARITY_CUTOFF
    )

    if matches:
        best = matches[0]

        return best, KB_INDEX[best], 0.9

    return None, None, 0.0


# =========================================================
# REGRAS DE VALIDAÇÃO
# =========================================================

def is_invalid_cargo(entity):

    entity = normalize(entity)

    if entity in ACTION_VERBS:
        return True

    invalid_terms = {
        "remoto",
        "híbrido",
        "presencial",
        "home office",
        "day-off",
        "inovador",
        "urgente",
        "pj",
        "clt"
    }

    if entity in invalid_terms:
        return True

    return False


# =========================================================
# CORREÇÃO DE DATASET
# =========================================================

def fix_dataset(dataset):

    corrected = []

    stats = defaultdict(int)

    for item in dataset:

        text = item["text"]

        new_entities = []

        for start, end, label in item["entities"]:

            if start < 0 or end > len(text):
                stats["invalid_offsets"] += 1
                continue

            entity_text = text[start:end].strip()

            if not entity_text:
                stats["empty_entity"] += 1
                continue

            # ======================================
            # VALIDAÇÃO CARGO
            # ======================================

            if label == "CARGO":

                if is_invalid_cargo(entity_text):
                    stats["invalid_cargo_removed"] += 1
                    continue

            # ======================================
            # MATCH ONTOLOGY
            # ======================================

            matched_term, kb_label, score = find_best_match(entity_text)

            if kb_label:

                # se label diferente -> corrige
                if kb_label != label:

                    stats["label_corrected"] += 1

                    print(
                        f"[CORRIGIDO] "
                        f"'{entity_text}' "
                        f"{label} -> {kb_label}"
                    )

                    label = kb_label

            else:

                stats["not_found_in_kb"] += 1

            # ======================================
            # ADICIONA ENTIDADE
            # ======================================

            new_entities.append([
                start,
                end,
                label
            ])

            stats["valid_entities"] += 1

        corrected.append({
            "text": text,
            "entities": new_entities
        })

    return corrected, stats


# =========================================================
# MAIN
# =========================================================

if __name__ == "__main__":

    with open(INPUT_DATASET, "r", encoding="utf-8") as f:
        dataset = json.load(f)

    corrected_dataset, stats = fix_dataset(dataset)

    with open(OUTPUT_DATASET, "w", encoding="utf-8") as f:
        json.dump(
            corrected_dataset,
            f,
            ensure_ascii=False,
            indent=2
        )

    print("\n" + "=" * 60)
    print("DATASET CORRIGIDO")
    print("=" * 60)

    for key, value in stats.items():
        print(f"{key}: {value}")

    print("=" * 60)