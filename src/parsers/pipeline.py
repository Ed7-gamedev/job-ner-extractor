import string
import logging
from datetime import datetime

from src.regex.extractor import RegexExtractor
from src.regex.skill_matcher import SkillMatcher
from src.ner.extractor import SpaCyNERExtractor
from src.normalizers.cleaner import normalize_entity
from src.semantic.semantic_matcher import SemanticMatcher


# =========================================================
# PRIORITY CONFIG
# =========================================================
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


# =========================================================
# LOGGER
# =========================================================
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

        duration = (
            datetime.now() - self.start_time
        ).total_seconds()

        self.log.info(
            f"✅ Pipeline finished in {duration:.2f}s"
        )


# =========================================================
# PIPELINE
# =========================================================
class ExtractionPipeline:

    def __init__(self, use_semantic: bool = False):

        self.regex_extractor = RegexExtractor()
        self.skill_matcher = SkillMatcher()
        self.ner_extractor = SpaCyNERExtractor()

        self.semantic_matcher = (
            SemanticMatcher(threshold=0.82)
            if use_semantic else None
        )

        self.logger = PipelineLogger()

    # =====================================================
    # SAFE ENTITY NORMALIZATION
    # =====================================================
    def _normalize_entity_safe(self, entity):

        entity = entity.copy()

        # -------------------------------------------------
        # EXPERIENCE SPECIAL CASE
        # -------------------------------------------------
        if entity["label"] == "EXPERIENCE":

            text = entity["text"]

            if isinstance(text, dict):
                return entity

            entity["text"] = {
                "text": str(text),
                "min": entity.get("min"),
                "max": entity.get("max")
            }

            return entity

        # -------------------------------------------------
        # DEFAULT NORMALIZATION
        # -------------------------------------------------
        entity["text"] = normalize_entity(
            entity["text"],
            entity["label"]
        )

        return entity

    # =====================================================
    # LABEL MAP
    # =====================================================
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
        }.get(label)

    # =====================================================
    # OVERLAP RESOLUTION
    # =====================================================
    def _resolve_overlaps(self, entities):

        entities = sorted(
            entities,
            key=lambda x: (
                x["start"],
                -(x["end"] - x["start"])
            )
        )

        resolved = []

        for ent in entities:

            s, e = ent["start"], ent["end"]

            conflict_idx = -1

            for i, r in enumerate(resolved):

                rs, re = r["start"], r["end"]

                overlap = not (
                    e <= rs or s >= re
                )

                if overlap:
                    conflict_idx = i
                    break

            # ---------------------------------------------
            # CONFLICT FOUND
            # ---------------------------------------------
            if conflict_idx != -1:

                existing = resolved[conflict_idx]

                p1 = PRIORITY.get(ent["label"], 0)
                p2 = PRIORITY.get(existing["label"], 0)

                ent_len = e - s
                existing_len = (
                    existing["end"] - existing["start"]
                )

                replace = False

                # Higher priority wins
                if p1 > p2:
                    replace = True

                # Same priority -> larger span wins
                elif p1 == p2 and ent_len > existing_len:
                    replace = True

                # Cargo phrases beat skill overlap
                elif (
                    ent["label"] in ["CARGO", "CARGO_PHRASE"]
                    and existing["label"] == "SKILL"
                ):
                    replace = True

                if replace:
                    resolved[conflict_idx] = ent

            # ---------------------------------------------
            # NO CONFLICT
            # ---------------------------------------------
            else:
                resolved.append(ent)

        return resolved

    # =====================================================
    # DEDUP
    # =====================================================
    def _dedup_entities(self, values):

        seen = set()
        result = []

        for item in values:

            # ---------------------------------------------
            # DICT ENTITY
            # ---------------------------------------------
            if isinstance(item, dict):

                key = (
                    item.get("text"),
                    item.get("min"),
                    item.get("max")
                )

            # ---------------------------------------------
            # STRING ENTITY
            # ---------------------------------------------
            else:
                key = item

            if key not in seen:

                seen.add(key)
                result.append(item)

        return result

    # =====================================================
    # MAIN PROCESS
    # =====================================================
    def process(self, text: str):

        self.logger.start()
        self.logger.step("Starting extraction pipeline")

        # =================================================
        # 1. EXTRACTION
        # =================================================
        regex_ents = self.regex_extractor.extract(text)
        skill_ents = self.skill_matcher.extract(text)
        ner_ents = self.ner_extractor.extract(text)

        self.logger.stats("Regex", len(regex_ents))
        self.logger.stats("Skills", len(skill_ents))
        self.logger.stats("NER", len(ner_ents))

        # =================================================
        # 2. CLEAN NER
        # =================================================
        cleaned_ner = [
            e for e in ner_ents
            if len(e["text"].split()) <= 4
        ]

        self.logger.stats(
            "Clean NER",
            len(cleaned_ner)
        )

        # =================================================
        # 3. SEMANTIC
        # =================================================
        semantic_ents = []

        if self.semantic_matcher:

            already = [
                (e["start"], e["end"])
                for e in (
                    regex_ents
                    + skill_ents
                    + cleaned_ner
                )
            ]

            semantic_ents = self.semantic_matcher.extract(
                text,
                matched_spans=already
            )

            self.logger.stats(
                "Semantic",
                len(semantic_ents)
            )

        else:
            self.logger.step("Semantic skipped")

        # =================================================
        # 4. MERGE
        # =================================================
        all_entities = (
            regex_ents
            + skill_ents
            + cleaned_ner
            + semantic_ents
        )

        self.logger.stats(
            "Pre-merge",
            len(all_entities)
        )

        resolved = self._resolve_overlaps(
            all_entities
        )

        self.logger.stats(
            "Post-merge",
            len(resolved)
        )

        # =================================================
        # 5. NORMALIZE
        # =================================================
        self.logger.step("Normalizing")

        normalized_entities = []

        for entity in resolved:

            normalized = self._normalize_entity_safe(
                entity
            )

            normalized_entities.append(normalized)

        resolved = normalized_entities

        # =================================================
        # 6. STRUCTURE
        # =================================================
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

        for entity in resolved:

            key = self._map_label(
                entity["label"]
            )

            if not key:
                continue

            value = entity["text"]

            structured[key].append(value)

        # =================================================
        # 7. DEDUP
        # =================================================
        for key in structured:

            structured[key] = self._dedup_entities(
                structured[key]
            )

        # =================================================
        # 8. FINAL LOG
        # =================================================
        self.logger.step(
            "Structuring completed"
        )

        for k, v in structured.items():

            if v:
                self.logger.stats(k, len(v))

        self.logger.done()

        # =================================================
        # 9. RESPONSE
        # =================================================
        return {
            "text": text,
            "raw_entities": resolved,
            "structured": structured
        }