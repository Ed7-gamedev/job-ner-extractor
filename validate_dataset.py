import json
import re
from fix_dataset import parse_dirty_json

def extract_entities_for_validation(json_file, output_txt):
    try:
        data = parse_dirty_json(json_file)
    except json.JSONDecodeError as e:
        print(f"Error loading JSON: {e}")
        return

    with open(output_txt, "w", encoding="utf-8") as out:
        out.write("FORMAT: [JOB_ID] -> [WORD EXTRACTED BY OFFSET] -> [LABEL]\n")
        out.write("-" * 80 + "\n")
        
        for doc_id, item in enumerate(data):
            text = item.get("text", "")
            entities = item.get("entities", [])
            
            for start, end, label in entities:
                # Extract exactly the characters the model is taught to read based on offsets
                palavra_extraida = text[start:end]
                
                # Save to output file
                out.write(f"[{doc_id:04d}] -> '{palavra_extraida}' -> {label}\n")

    print(f"Success! {len(data)} jobs analyzed.")
    print(f"Open '{output_txt}' to look for wrong offsets or punctuation attached to words.")

if __name__ == "__main__":
    extract_entities_for_validation("dataset.json", "validation_v6.txt")
