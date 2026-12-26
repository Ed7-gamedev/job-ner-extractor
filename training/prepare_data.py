import json
import spacy
from spacy.tokens import DocBin
from spacy.util import filter_spans
import random
import os
from collections import defaultdict


# =========================
# UTILITÁRIOS
# =========================

def remove_duplicates(data):
    seen = set()
    unique = []

    for item in data:
        text = item["text"].strip()
        if text not in seen:
            seen.add(text)
            unique.append(item)

    return unique


def validate_entity(text, start, end):
    return 0 <= start < end <= len(text)


def load_json(path):
    if not os.path.exists(path):
        print(f"Arquivo não encontrado: {path}")
        return []
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


# =========================
# MERGE DOS DATASETS
# =========================

def build_dataset(base_data, chaos_data, mix_data):
    base_sample = base_data[: len(base_data)]  

    combined = base_sample + chaos_data + mix_data

    combined = remove_duplicates(combined)

    return combined


# =========================
# PIPELINE PRINCIPAL
# =========================

def convert_to_spacy(
    base_json,
    chaos_json,
    mix_json,
    output_train,
    output_dev,
    split_ratio=0.8
):
    nlp = spacy.blank("pt")

    base_data = load_json(base_json)
    chaos_data = load_json(chaos_json)
    mix_data = load_json(mix_json)

    print("\n========================")
    print(f"Base dataset: {len(base_data)}")
    print(f"Chaos dataset: {len(chaos_data)}")
    print(f"Mix dataset: {len(mix_data)}")

    data = build_dataset(base_data, chaos_data[:len(chaos_data)//2], mix_data)

    print(f"Dataset combinado: {len(data)}")
    print("========================\n")

    # shuffle seguro
    rng = random.Random(30)
    rng.shuffle(data)

    # split
    split_idx = int(len(data) * split_ratio)
    train_data = data[:split_idx]
    dev_data = data[split_idx:]

    print(f"Train: {len(train_data)}")
    print(f"Dev: {len(dev_data)}")

    # =========================
    # PROCESSAMENTO
    # =========================

    def process(subset, output_file):
        db = DocBin()

        skipped_alignment = 0
        skipped_invalid = 0
        total_entities = 0

        label_stats = defaultdict(int)

        for item in subset:
            text = item["text"].replace("\u200b", " ").strip()
            entities = item["entities"]

            doc = nlp.make_doc(text)
            ents = []

            for start, end, label in entities:
                total_entities += 1

                if not validate_entity(text, start, end):
                    skipped_invalid += 1
                    continue

                entity_text = text[start:end]

                span = doc.char_span(
                    start,
                    end,
                    label=label,
                    alignment_mode="contract"   # 🔥 MELHORIA CRÍTICA
                )

                if span is None:
                    skipped_alignment += 1
                    continue

                ents.append(span)
                label_stats[label] += 1

            ents = sorted(ents, key=lambda x: len(x), reverse=True)
            doc.ents = filter_spans(ents)

            db.add(doc)

        db.to_disk(output_file)

        # =========================
        # RELATÓRIO
        # =========================

        print("\n========================")
        print(f"Arquivo salvo: {output_file}")
        print("========================")

        print(f"Documentos: {len(subset)}")
        print(f"Total entidades: {total_entities}")
        print(f"Alignment errors: {skipped_alignment}")
        print(f"Invalid entities: {skipped_invalid}")

        print("\nDistribuição de labels:")
        for label, count in sorted(label_stats.items()):
            print(f"{label}: {count}")

        print("========================\n")

    process(train_data, output_train)
    process(dev_data, output_dev)



if __name__ == "__main__":
    base_dir = os.path.dirname(__file__)

    dataset_path = os.path.join(base_dir, "..", "dataset.json")
    chaos_path = os.path.join(base_dir, "..", "dataset_caos_corrigido.json")
    mix_path = os.path.join(base_dir, "..", "dataset_mix.json")



    train_path = os.path.join(base_dir, "train.spacy")
    dev_path = os.path.join(base_dir, "dev.spacy")

    convert_to_spacy(
        dataset_path,
        chaos_path,
        mix_path,
        train_path,
        dev_path
    )