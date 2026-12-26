from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Any, Dict, List

from src.pipeline.orchestrator import HybridExtractionPipeline


def run_benchmark(texts: List[str], ner_engine: str = "transformer", use_semantic: bool = False) -> Dict[str, Any]:
    pipeline = HybridExtractionPipeline(ner_engine=ner_engine, use_semantic=use_semantic)

    # Warmup
    if texts:
        pipeline.process(texts[0])

    latencies_ms: List[float] = []
    total_entities = 0
    for text in texts:
        t0 = time.perf_counter()
        res = pipeline.process(text)
        dt = (time.perf_counter() - t0) * 1000.0
        latencies_ms.append(dt)
        total_entities += len(res.entities)

    avg_ms = sum(latencies_ms) / len(latencies_ms) if latencies_ms else 0.0
    return {
        "engine": ner_engine,
        "use_semantic": use_semantic,
        "docs": len(texts),
        "total_entities": total_entities,
        "avg_latency_ms": round(avg_ms, 2),
        "models_used": pipeline.models_used,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Benchmark Job NER Extractor 2.0 CPU latency")
    parser.add_argument("--dataset", default="dataset.json")
    parser.add_argument("--limit", type=int, default=50)
    parser.add_argument("--engine", default="transformer")
    parser.add_argument("--semantic", action="store_true")
    args = parser.parse_args()

    path = Path(args.dataset)
    with open(path, "r", encoding="utf-8") as fh:
        raw = json.load(fh)
    sample_texts = [item["text"] for item in raw[: args.limit] if item.get("text")]

    report = run_benchmark(sample_texts, ner_engine=args.engine, use_semantic=args.semantic)
    print(json.dumps(report, indent=2, ensure_ascii=False))
