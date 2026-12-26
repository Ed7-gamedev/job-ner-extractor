from __future__ import annotations

import logging
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml

from src.ner.base import BaseNER
from src.ner.spacy_ner import SpacyNER
from src.ner.transformer_ner import TransformerNER
from src.normalizers.cleaner import normalize_entity
from src.ontology.resolver import OntologyResolver
from src.pipeline.confidence import ConfidenceCalibrator
from src.pipeline.merger import EntityMerger
from src.pipeline.validator import EntityValidator
from src.preprocessing.language_detector import LanguageDetector
from src.preprocessing.normalizer import TextNormalizer
from src.preprocessing.section_splitter import SectionSplitter
from src.regex.engine import RegexEngine
from src.schemas.entities import Entity
from src.schemas.response import ExtractionResponse
from src.semantic.matcher import SemanticMatcher

logger = logging.getLogger("HYBRID_PIPELINE_V2")


class HybridExtractionPipeline:
    """
    Job NER Extractor 2.0 — Hybrid Multilingual Information Extraction System.

    Layers:
      1. Text Preprocessing (with exact original offset preservation)
      2. Parallel Extraction: Regex Engine + Ontology Exact/Alias + Transformer/spaCy NER
      3. Semantic Matcher (optional fallback)
      4. Entity Merger (configurable per-category priority + nested support)
      5. Entity Normalizer & Ontology Resolver
      6. Validation & Calibration -> Structured JSON
    """

    def __init__(
        self,
        settings_path: str | Path = "config/settings.yaml",
        use_semantic: Optional[bool] = None,
        ner_engine: Optional[str] = None,
        ner_backend: Optional[BaseNER] = None,
    ):
        self.settings = self._load_yaml(settings_path)
        ner_cfg = self.settings.get("ner", {})
        pre_cfg = self.settings.get("preprocessing", {})
        regex_cfg = self.settings.get("regex", {})
        ont_cfg = self.settings.get("ontology", {})
        sem_cfg = self.settings.get("semantic", {})
        pipe_cfg = self.settings.get("pipeline", {})

        # 1. Preprocessing
        self.normalizer = TextNormalizer(
            normalize_whitespace=pre_cfg.get("normalize_whitespace", True),
            remove_control_chars=pre_cfg.get("remove_control_chars", True),
        )
        self.language_detector = LanguageDetector() if pre_cfg.get("detect_language", True) else None
        self.section_splitter = SectionSplitter() if pre_cfg.get("split_sections", True) else None

        # 2. Deterministic & Ontology
        self.regex_engine = (
            RegexEngine(extract_cargo_phrases=regex_cfg.get("extract_cargo_phrases", True))
            if regex_cfg.get("enabled", True)
            else None
        )
        self.ontology_resolver = (
            OntologyResolver(data_dir=ont_cfg.get("data_dir"))
            if ont_cfg.get("enabled", True)
            else OntologyResolver()
        )
        self.enable_ontology_exact = ont_cfg.get("enable_exact_matching", True)

        # 3. NER Engine(s)
        self.ner_engine_name = ner_engine or ner_cfg.get("engine", "transformer")
        self.primary_ner: Optional[BaseNER] = ner_backend
        self.fallback_ner: Optional[BaseNER] = None
        self.models_used: List[str] = []

        if self.primary_ner is None:
            if self.ner_engine_name in ("transformer", "hybrid"):
                t_ner = TransformerNER(
                    model_path=ner_cfg.get("model_path", "models/transformer"),
                    onnx_path=ner_cfg.get("onnx_path"),
                    use_onnx=ner_cfg.get("use_onnx", False),
                    device=ner_cfg.get("device", "cpu"),
                    max_length=ner_cfg.get("max_length", 256),
                    confidence_threshold=ner_cfg.get("confidence_threshold", 0.50),
                    local_files_only=ner_cfg.get("local_files_only", True),
                )
                if t_ner.is_available():
                    self.primary_ner = t_ner
                    self.models_used.append(ner_cfg.get("model", "xlm-roberta-base"))
                elif ner_cfg.get("fallback", "spacy") == "spacy":
                    s_ner = SpacyNER(model_path=ner_cfg.get("spacy_model_path"))
                    if s_ner.is_available():
                        self.primary_ner = s_ner
                        self.models_used.append("spacy")
            elif self.ner_engine_name == "spacy":
                s_ner = SpacyNER(model_path=ner_cfg.get("spacy_model_path"))
                if s_ner.is_available():
                    self.primary_ner = s_ner
                    self.models_used.append("spacy")
        else:
            if self.primary_ner.is_available():
                self.models_used.append(self.primary_ner.name)

        # 4. Semantic Matcher
        semantic_enabled = use_semantic if use_semantic is not None else sem_cfg.get("enabled", False)
        self.semantic_matcher: Optional[SemanticMatcher] = (
            SemanticMatcher(
                ontology_resolver=self.ontology_resolver,
                model_name=sem_cfg.get("model", "intfloat/multilingual-e5-small"),
                threshold=sem_cfg.get("threshold", 0.82),
                max_ngram=sem_cfg.get("max_ngram", 3),
                local_files_only=sem_cfg.get("local_files_only", True),
            )
            if semantic_enabled
            else None
        )
        if self.semantic_matcher is not None:
            self.models_used.append(sem_cfg.get("model", "intfloat/multilingual-e5-small"))

        # 5. Merger, Validator & Calibrator
        self.merger = EntityMerger(
            allow_nested_entities=pipe_cfg.get("allow_nested_entities", True),
        )
        self.validator = EntityValidator()
        self.calibrator = ConfidenceCalibrator()

    @staticmethod
    def _load_yaml(path: str | Path) -> Dict[str, Any]:
        p = Path(path)
        if not p.exists():
            return {}
        with open(p, "r", encoding="utf-8") as fh:
            return yaml.safe_load(fh) or {}

    def _normalize_and_enrich(self, entities: List[Entity]) -> List[Entity]:
        for ent in entities:
            # Regex & ontology extractors already produce canonical/structured normalized values
            if ent.source not in ("regex", "ontology") and not isinstance(ent.normalized, dict):
                ent.normalized = normalize_entity(ent.text, ent.label)
            self.ontology_resolver.enrich_entity(ent)
            self.calibrator.calibrate(ent)
        return entities

    def _build_structured(self, entities: List[Entity]) -> Dict[str, List[Any]]:
        structured: Dict[str, List[Any]] = {}
        seen_by_key: Dict[str, set[str]] = {}

        for ent in entities:
            key = self.validator.structured_key_for(ent.label)
            if not key:
                continue
            structured.setdefault(key, [])
            seen_by_key.setdefault(key, set())

            val = ent.normalized
            dedup_sig = repr(val) if isinstance(val, dict) else str(val).lower()
            if dedup_sig not in seen_by_key[key]:
                seen_by_key[key].add(dedup_sig)
                structured[key].append(val)

        return structured

    def process(self, text: str) -> ExtractionResponse:
        if not text or not text.strip():
            return ExtractionResponse(
                language="unknown",
                metadata={
                    "processing_mode": "offline",
                    "models_used": self.models_used,
                },
            )

        # 1. Preprocessing
        norm_text, offset_mapper = self.normalizer.normalize(text)
        language = self.language_detector.detect(norm_text) if self.language_detector else "unknown"
        sections = self.section_splitter.split(norm_text) if self.section_splitter else {}

        # 2. Parallel extraction: Regex + Ontology + NER
        raw_entities: List[Entity] = []
        with ThreadPoolExecutor(max_workers=3) as executor:
            futures = []
            if self.regex_engine is not None:
                futures.append(executor.submit(self.regex_engine.extract, norm_text))
            if self.enable_ontology_exact:
                futures.append(executor.submit(self.ontology_resolver.extract, norm_text))
            if self.primary_ner is not None and self.primary_ner.is_available():
                futures.append(executor.submit(self.primary_ner.extract, norm_text))

            for fut in futures:
                raw_entities.extend(fut.result())

        # 3. Semantic Matcher on uncovered spans
        if self.semantic_matcher is not None:
            covered = [(e.start, e.end) for e in raw_entities]
            raw_entities.extend(self.semantic_matcher.extract(norm_text, matched_spans=covered))

        # 4. Merge
        merged = self.merger.merge(raw_entities)

        # 5. Map offsets back to ORIGINAL text and sync exact original slice
        for ent in merged:
            orig_start, orig_end = offset_mapper.map_span(ent.start, ent.end)
            ent.start = orig_start
            ent.end = orig_end
            ent.text = text[orig_start:orig_end]

        # 6. Normalize, enrich with ontology, calibrate, and validate
        enriched = self._normalize_and_enrich(merged)
        validated = self.validator.validate(enriched, text)
        structured = self._build_structured(validated)

        return ExtractionResponse(
            language=language,
            entities=[e.to_output_dict() for e in validated],
            structured=structured,
            sections=sections,
            metadata={
                "processing_mode": "offline",
                "models_used": self.models_used,
            },
        )
