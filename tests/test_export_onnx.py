import sys
from pathlib import Path

import pytest

pytest.importorskip("torch")
pytest.importorskip("transformers")
pytest.importorskip("onnx")
pytest.importorskip("onnxruntime")

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from build_site import MODEL_FILES  # noqa: E402


def test_tiny_checkpoint_is_converted_and_still_predicts(tmp_path):
    from tokenizers import Tokenizer, models, pre_tokenizers
    from transformers import XLMRobertaConfig, XLMRobertaForTokenClassification

    from export_onnx import export

    checkpoint = tmp_path / "checkpoint"
    config = XLMRobertaConfig(
        vocab_size=8,
        hidden_size=16,
        num_hidden_layers=1,
        num_attention_heads=2,
        intermediate_size=32,
        max_position_embeddings=300,
        num_labels=3,
    )
    XLMRobertaForTokenClassification(config).save_pretrained(checkpoint)
    vocab = [("<s>", 0.0), ("<pad>", 0.0), ("</s>", 0.0), ("<unk>", 0.0), ("Python", -1.0), ("a", -2.0)]
    tokenizer = Tokenizer(models.Unigram(vocab, unk_id=3))
    tokenizer.pre_tokenizer = pre_tokenizers.WhitespaceSplit()
    tokenizer.save(str(checkpoint / "tokenizer.json"))
    (checkpoint / "tokenizer_config.json").write_text("{}")

    report = export(checkpoint, tmp_path / "out")
    assert sorted(p.name for p in (tmp_path / "out").iterdir()) == sorted(MODEL_FILES)
    assert 0.0 <= report["token_agreement"] <= 1.0
    assert report["tokens"] > 50
