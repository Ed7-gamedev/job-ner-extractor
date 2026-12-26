import json
import re
import sys
from src.regex.skill_matcher import SkillMatcher
from src.regex.extractor import RegexExtractor

def parse_dirty_json(file_path):
    # The JSON file might have unseparated objects.
    # We dynamically read and fix it to load as an Array.
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()
    
    content = re.sub(r'\}\s*\{', '},\n{', content)
    content = content.strip()
    if not content.startswith('['):
        content = '[' + content
    if not content.endswith(']'):
        content = content + ']'
        
    return json.loads(content)

def auto_annotate(text):
    skill_matcher = SkillMatcher()
    regex_extractor = RegexExtractor()
    
    entities = []
    
    # Extract entities using core pipeline logic
    skill_ents = skill_matcher.extract(text)
    regex_ents = regex_extractor.extract(text)
    
    # Merge all extracted entities
    all_ents = skill_ents + regex_ents
    
    # Resolve overlaps (prioritize longer spans)
    all_ents.sort(key=lambda x: (x["start"], -x["end"]))
    resolved_entities = []
    
    for ent in all_ents:
        start, end = ent["start"], ent["end"]
        overlap = False
        for res_start, res_end, _ in resolved_entities:
            if max(start, res_start) < min(end, res_end):
                overlap = True
                break
        if not overlap:
            resolved_entities.append([start, end, ent["label"]])
            
    # Sort strictly by start position for spaCy format
    resolved_entities.sort(key=lambda x: x[0])
    return resolved_entities

def fix_dataset(input_file, output_file):
    data = parse_dirty_json(input_file)
    fixed_data = []
    
    for item in data:
        text = item.get("text", "")
        # Re-annotate entities using the core heuristic and regex extractors to ensure standardization
        entities = auto_annotate(text)
        fixed_data.append({
            "text": text,
            "entities": entities
        })
        
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(fixed_data, f, ensure_ascii=False, indent=4)
        
    print(f"Success! {len(fixed_data)} jobs were cleaned and offsets fixed mathematically. Saved to {output_file}.")

if __name__ == "__main__":
    fix_dataset("dataset_example.json", "dataset_corrected.json")
