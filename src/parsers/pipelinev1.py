from src.regex.extractor import RegexExtractor
from src.regex.skill_matcher import SkillMatcher
from src.ner.extractor import SpaCyNERExtractor
from src.normalizers.cleaner import normalize_entity
from src.ontology.knowledge_base import ACTION_VERBS
from src.semantic.semantic_matcher import SemanticMatcher
import string

PRIORITY = {
    "SALARY": 100,
    "CARGO_PHRASE": 98,
    "CARGO": 95,       # High priority: "Desenvolvedor Java" (SkillMatcher, long span) wins over "Java" (SKILL)
    "EXPERIENCE": 90,
    "CONTRACT": 80,
    "SKILL": 60,
    "FRAMEWORK": 55,
    "TOOL": 55,
    "DATABASE": 50,
    "CLOUD": 50,
    "CONCEPT": 45,
    "EDUCATION": 45,
    "WORK_MODEL": 40,
    "LOCATION": 30,
    "LANGUAGE": 30
}

class ExtractionPipeline:
    def __init__(self, use_semantic: bool = False):
        self.regex_extractor = RegexExtractor()
        self.skill_matcher = SkillMatcher()
        self.ner_extractor = SpaCyNERExtractor()
        # SemanticMatcher is optional (lazy: only loads the model when process() is called)
        self.semantic_matcher = SemanticMatcher(threshold=0.82) if use_semantic else None

    def _resolve_overlaps(self, entities):
        # Sort by start position, and in case of a tie, longest span first
        sorted_entities = sorted(entities, key=lambda x: (x["start"], -x["end"]))

        resolved = []
        for ent in sorted_entities:
            conflict_idx = -1
            for i, res_ent in enumerate(resolved):
                if not (ent["end"] <= res_ent["start"] or ent["start"] >= res_ent["end"]):
                    conflict_idx = i
                    break

            if conflict_idx != -1:
                res_ent = resolved[conflict_idx]
                p1 = PRIORITY.get(ent["label"], 0)
                p2 = PRIORITY.get(res_ent["label"], 0)
                if p1 > p2 or (p1 == p2 and (ent["end"] - ent["start"]) > (res_ent["end"] - res_ent["start"])):
                    resolved[conflict_idx] = ent
            else:
                resolved.append(ent)

        return resolved

    def _is_action_entity(self, text: str, label: str) -> bool:
        """Rejects entities that start with an action verb (false positives for CARGO)."""
        if label != "CARGO":
            return False
        first_word = text.strip().split()[0].lower() if text.strip() else ""
        return first_word in ACTION_VERBS

    def _is_valid_ner_entity(self, text: str) -> bool:
        words = text.split()
        # Long phrases are not named entities
        if len(words) > 4:
            return False
            
        # Reject structural punctuation
        if any(char in text for char in [":", ";", "\n", "•", "*", "—", "–", "!", "?"]):
            return False
            
        # Reject text fragments starting with common pronouns/verbs (NER hallucination in English)
        invalid_starters = {"how", "make", "what", "who", "where", "when", "your", "our", "the", "we", "a", "an", "this", "that", "it", "to", "for", "in", "on", "at", "by", "with"}
        first_word = words[0].lower() if words else ""
        if first_word in invalid_starters:
            return False
            
        return True

    def process(self, text: str):
        regex_ents = self.regex_extractor.extract(text)
        skill_ents = self.skill_matcher.extract(text)
        ner_ents = self.ner_extractor.extract(text)

        # Categories managed by Ontology/Regex — NER should not try to guess them
        EXACT_LABELS = {"SKILL", "FRAMEWORK", "DATABASE", "CLOUD", "WORK_MODEL", "TOOL", "CONCEPT", "EDUCATION", "EXPERIENCE", "CARGO_PHRASE"}

        cleaned_ner_ents = []
        for ent in ner_ents:
            if ent["label"] in EXACT_LABELS:
                continue
            cleaned_text = ent["text"].strip(string.punctuation + " \t\n–")
            if not cleaned_text:
                continue
            ent["text"] = cleaned_text

            # Entity Validation Layer: Discard phrase hallucinations
            if not self._is_valid_ner_entity(ent["text"]):
                continue

            # Discard CARGO false positives (action verbs)
            if self._is_action_entity(ent["text"], ent["label"]):
                continue

            cleaned_ner_ents.append(ent)

        all_ents = regex_ents + skill_ents + cleaned_ner_ents

        # == SEMANTIC LAYER (Multilingual fallback) ==
        # Only activates if SemanticMatcher was enabled during pipeline construction.
        # Operates exclusively on spans not yet covered.
        if self.semantic_matcher is not None:
            already_covered = [(e["start"], e["end"]) for e in all_ents]
            semantic_ents = self.semantic_matcher.extract(text, matched_spans=already_covered)
            # Semantic entities already come with normalized_text pre-resolved
            all_ents = all_ents + semantic_ents

        resolved_ents = self._resolve_overlaps(all_ents)

        # Expanded structured schema
        structured_data = {
            "skills": [],
            "frameworks": [],
            "tools": [],
            "database": [],
            "cloud": [],
            "concepts": [],
            "education": [],
            "salary": [],
            "cargo": [],
            "contract": [],
            "work_model": [],
            "experience": [],
            "location": [],
            "language": []
        }

        label_to_key = {
            "SKILL": "skills",
            "FRAMEWORK": "frameworks",
            "TOOL": "tools",
            "DATABASE": "database",
            "CLOUD": "cloud",
            "CONCEPT": "concepts",
            "EDUCATION": "education",
            "SALARY": "salary",
            "CARGO": "cargo",
            "CARGO_PHRASE": "cargo",
            "CONTRACT": "contract",
            "WORK_MODEL": "work_model",
            "EXPERIENCE": "experience",
            "LOCATION": "location",
            "LANGUAGE": "language"
        }
        for ent in resolved_ents:
            label = ent["label"]
            normalized_text = normalize_entity(ent["text"], label)
            ent["normalized_text"] = normalized_text
            key = label_to_key.get(label)
            if key and normalized_text:
                structured_data[key].append(normalized_text)

        # Deduplication
        for k in structured_data:
            unique_list = []
            for item in structured_data[k]:
                if item not in unique_list:
                    unique_list.append(item)
            structured_data[k] = unique_list

        return {
            "text": text,
            "raw_entities": resolved_ents,
            "structured": structured_data
        }
