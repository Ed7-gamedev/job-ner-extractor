from typing import List

from src.ner.base import BaseNER
from src.pipeline.merger import EntityMerger
from src.pipeline.orchestrator import HybridExtractionPipeline
from src.schemas.entities import Entity


class MockTransformerNER(BaseNER):
    name = "mock-xlm-roberta"

    def extract(self, text: str) -> List[Entity]:
        entities: List[Entity] = []
        if "Senior Python Developer" in text:
            s = text.index("Senior Python Developer")
            entities.append(
                Entity(
                    text="Senior Python Developer",
                    normalized="Senior Python Developer",
                    label="ROLE",
                    start=s,
                    end=s + len("Senior Python Developer"),
                    confidence=0.96,
                    source="transformer",
                )
            )
        if "London" in text:
            s = text.index("London")
            entities.append(
                Entity(
                    text="London",
                    normalized="London",
                    label="LOCATION",
                    start=s,
                    end=s + len("London"),
                    confidence=0.94,
                    source="transformer",
                )
            )
        return entities


def test_merger_allows_nested_language_inside_role():
    merger = EntityMerger(allow_nested_entities=True)
    role = Entity(
        text="Senior Python Developer",
        normalized="Senior Python Developer",
        label="ROLE",
        start=10,
        end=33,
        confidence=0.96,
        source="transformer",
    )
    lang = Entity(
        text="Python",
        normalized="Python",
        label="PROGRAMMING_LANGUAGE",
        start=17,
        end=23,
        confidence=0.99,
        source="ontology",
    )
    merged = merger.merge([role, lang])
    assert len(merged) == 2


def test_hybrid_pipeline_end_to_end_with_original_offsets():
    raw_text = "   We need a   Senior Python Developer with 5 years of experience in London. Salary: $5,000 per month."
    pipeline = HybridExtractionPipeline(use_semantic=False, ner_backend=MockTransformerNER())
    resp = pipeline.process(raw_text)

    assert resp.language == "en"
    assert resp.metadata["processing_mode"] == "offline"
    assert "mock-xlm-roberta" in resp.metadata["models_used"]

    # Every entity offset must slice the exact original text
    for ent in resp.entities:
        assert raw_text[ent["start"] : ent["end"]] == ent["text"]

    labels = {e["label"] for e in resp.entities}
    assert "ROLE" in labels
    assert "PROGRAMMING_LANGUAGE" in labels
    assert "EXPERIENCE" in labels
    assert "SALARY" in labels
    assert "LOCATION" in labels
