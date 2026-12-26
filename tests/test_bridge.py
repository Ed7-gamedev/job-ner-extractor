import json
import sys
import threading
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "web"))

import bridge  # noqa: E402

TEXT = "🚀 Senior Python Developer in Lisbon. Salary: €3.500"


def _tokens_for(text, word, label):
    start = bridge.normalize(text).index(word)
    return json.dumps(
        {
            "pred_ids": [0, 1, 0],
            "probs": [1.0, 0.9, 1.0],
            "offsets": [[0, 0], [start, start + len(word)], [0, 0]],
            "id2label": {"0": "O", "1": f"B-{label}"},
        }
    )


def test_without_tokens_only_rules_and_ontology_run():
    result = json.loads(bridge.extract(TEXT))
    assert {e["source"] for e in result["entities"]} <= {"regex", "ontology"}
    assert "Python" in result["structured"]["programming_languages"]
    assert result["metadata"]["models_used"] == []


def test_model_tokens_become_entities_at_original_offsets():
    text = "  🚀 Senior   Python Developer in Lisbon."
    result = json.loads(bridge.extract(text, _tokens_for(text, "Lisbon", "LOCATION")))
    city = next(e for e in result["entities"] if e["label"] == "LOCATION")
    assert city["source"] == "transformer"
    assert text[city["start"] : city["end"]] == "Lisbon"


def test_model_tokens_do_not_leak_into_the_next_call():
    bridge.extract(TEXT, _tokens_for(TEXT, "Lisbon", "LOCATION"))
    result = json.loads(bridge.extract(TEXT))
    assert all(e["source"] != "transformer" for e in result["entities"])


def test_works_where_threads_cannot_start(monkeypatch):
    def refuse(self):
        raise RuntimeError("can't start new thread")

    monkeypatch.setattr(threading.Thread, "start", refuse)
    assert json.loads(bridge.extract(TEXT))["entities"]


@pytest.mark.parametrize("text", ["", "   \n "])
def test_blank_text_returns_no_entities(text):
    assert json.loads(bridge.extract(text))["entities"] == []
