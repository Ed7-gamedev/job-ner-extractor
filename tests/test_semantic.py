import numpy as np

from src.semantic.matcher import SemanticMatcher


class MockEmbeddingProvider:
    def encode(self, texts, is_query=False, batch_size=32):
        vecs = []
        for t in texts:
            low = t.lower()
            if "react" in low or "frontend ui library" in low:
                vecs.append([1.0, 0.0, 0.0])
            elif "postgres" in low:
                vecs.append([0.0, 1.0, 0.0])
            elif is_query:
                vecs.append([0.0, 0.0, 0.0])
            else:
                vecs.append([0.0, 0.0, 1.0])
        return np.array(vecs, dtype=np.float32)


def test_semantic_matcher_alias_and_embeddings():
    matcher = SemanticMatcher(
        embedding_provider=MockEmbeddingProvider(),
        threshold=0.80,
    )
    # "JS" is matched via Stage 1/2 (ontology alias), "frontend ui library" via Stage 3 (embeddings)
    text = "JS and frontend ui library."
    ents = matcher.extract(text, matched_spans=[(3, 6)])  # mark "and" covered so "JS" is isolated
    norms = {(e.normalized, e.label, e.source) for e in ents}

    assert ("JavaScript", "PROGRAMMING_LANGUAGE", "semantic") in norms
    assert ("React", "FRAMEWORK", "semantic") in norms
