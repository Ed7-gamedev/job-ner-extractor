import argparse
import json
import sys

from src.pipeline.orchestrator import HybridExtractionPipeline

if sys.stdout.encoding != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")


def run_inference(text: str, use_semantic: bool = False, engine: str = "transformer"):
    print(f"Job Description Text:\n{text}\n")
    print("-" * 50)
    print(f"Engine: {engine} | Semantic: {use_semantic}")

    pipeline = HybridExtractionPipeline(use_semantic=use_semantic, ner_engine=engine)
    result = pipeline.process(text)

    print("-" * 50)
    print(json.dumps(result.model_dump(), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Job NER Extractor 2.0 — Inference")
    parser.add_argument("--semantic", action="store_true", help="Enable multilingual Semantic layer")
    parser.add_argument("--engine", default="transformer", choices=["transformer", "spacy", "hybrid"])
    parser.add_argument("--text", type=str, default=None, help="Job description text")
    args = parser.parse_args()

    default_text = (
        "We need a Senior Python Developer with 5+ years of experience in Django and AWS. "
        "Salary: $5,000 per month. Contact: jobs@example.com or +351 912345678. "
        "Start date: January 2026."
    )

    run_inference(args.text or default_text, use_semantic=args.semantic, engine=args.engine)
