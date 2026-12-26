import string
import logging
from datetime import datetime

from src.regex.extractor import RegexExtractor
from src.regex.skill_matcher import SkillMatcher
from src.ner.extractor import SpaCyNERExtractor
from src.normalizers.cleaner import normalize_entity
from src.semantic.semantic_matcher import SemanticMatcher

# -------------------------
# PRIORITY FIX (CRÍTICO)
# -------------------------
PRIORITY = {
    "SALARY": 110,
    "EXPERIENCE": 100,
    "CARGO_PHRASE": 95,
    "CARGO": 90,
    "CONTRACT": 80,
    "SKILL": 70,
    "FRAMEWORK": 65,
    "TOOL": 60,
    "DATABASE": 55,
    "CLOUD": 55,
    "CONCEPT": 50,
    "EDUCATION": 45,
    "WORK_MODEL": 40,
    "LOCATION": 30,
    "LANGUAGE": 25
}

PRIORITY2 = {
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


# -------------------------
# LOGGER FIX
# -------------------------
class PipelineLogger:
    def __init__(self):
        self.start_time = None

        logging.basicConfig(
            level=logging.INFO,
            format="[%(asctime)s] %(levelname)s - %(message)s"
        )

        self.log = logging.getLogger("NER_PIPELINE")

    def start(self):
        self.start_time = datetime.now()
        self.log.info("🚀 Pipeline started")

    def step(self, msg):
        self.log.info(f"➡️ {msg}")

    def stats(self, label, value):
        self.log.info(f"📊 {label}: {value}")

    def done(self):
        duration = (datetime.now() - self.start_time).total_seconds()
        self.log.info(f"✅ Pipeline finished in {duration:.2f}s")


# -------------------------
# PIPELINE
# -------------------------
class ExtractionPipeline:
    def __init__(self, use_semantic: bool = False):
        self.regex_extractor = RegexExtractor()
        self.skill_matcher = SkillMatcher()
        self.ner_extractor = SpaCyNERExtractor()
        self.semantic_matcher = SemanticMatcher(threshold=0.82) if use_semantic else None
        self.logger = PipelineLogger()

    # -------------------------
    # OVERLAP RESOLUTION FIX
    # -------------------------
    def _resolve_overlaps(self, entities):
        entities = sorted(
            entities,
            key=lambda x: (x["start"], -(x["end"] - x["start"]))
        )

        resolved = []

        for ent in entities:
            s, e = ent["start"], ent["end"]

            conflict_idx = -1

            for i, r in enumerate(resolved):
                rs, re = r["start"], r["end"]

                if not (e <= rs or s >= re):
                    conflict_idx = i
                    break

            if conflict_idx != -1:
                existing = resolved[conflict_idx]

                p1 = PRIORITY.get(ent["label"], 0)
                p2 = PRIORITY.get(existing["label"], 0)

                if p1 > p2 or (
                    p1 == p2 and (e - s) > (existing["end"] - existing["start"])
                ):
                    resolved[conflict_idx] = ent
            else:
                resolved.append(ent)

        return resolved

    # -------------------------
    # LABEL MAP FIX SAFE
    # -------------------------
    def _map_label(self, label):
        return {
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
        }.get(label, None)

    # -------------------------
    # MAIN
    # -------------------------
    def process(self, text: str):

        self.logger.start()
        self.logger.step("Starting extraction pipeline")

        # 1. EXTRACTION
        regex_ents = self.regex_extractor.extract(text)
        skill_ents = self.skill_matcher.extract(text)
        ner_ents = self.ner_extractor.extract(text)

        self.logger.stats("Regex", len(regex_ents))
        self.logger.stats("Skills", len(skill_ents))
        self.logger.stats("NER", len(ner_ents))

        # 2. CLEAN NER
        cleaned_ner = [
            e for e in ner_ents
            if len(e["text"].split()) <= 4
        ]

        self.logger.stats("Clean NER", len(cleaned_ner))

        # 3. SEMANTIC
        semantic_ents = []

        if self.semantic_matcher:
            already = [(e["start"], e["end"]) for e in (regex_ents + skill_ents + cleaned_ner)]
            semantic_ents = self.semantic_matcher.extract(text, matched_spans=already)

            self.logger.stats("Semantic", len(semantic_ents))
        else:
            self.logger.step("Semantic skipped")

        # 4. MERGE
        all_entities = regex_ents + skill_ents + cleaned_ner + semantic_ents

        self.logger.stats("Pre-merge", len(all_entities))

        resolved = self._resolve_overlaps(all_entities)

        self.logger.stats("Post-merge", len(resolved))

        # 5. NORMALIZE (SAFE COPY FIX)
        self.logger.step("Normalizing")

        for e in resolved:
            e["text"] = normalize_entity(e["text"], e["label"])

        # 6. STRUCTURE
        structured = {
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

        for e in resolved:
            key = self._map_label(e["label"])
            if key:
                structured[key].append(e["text"])

        # dedup
        for k in structured:
            seen = set()
            deduped = []

            for item in structured[k]:

                # dict entity
                if isinstance(item, dict):
                    key = item.get("text")

                # string normal
                else:
                    key = item

                if key not in seen:
                    seen.add(key)
                    deduped.append(item)

            structured[k] = deduped

        # 7. FINAL LOG
        self.logger.step("Structuring completed")

        for k, v in structured.items():
            if v:
                self.logger.stats(k, len(v))

        self.logger.done()

        return {
            "text": text,
            "raw_entities": resolved,
            "structured": structured
        }