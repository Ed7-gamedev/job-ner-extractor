import json
import sys
import zipfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from build_site import MODEL_FILES, build  # noqa: E402


def _fake_model(folder: Path) -> bytes:
    folder.mkdir()
    for name in MODEL_FILES[1:]:
        (folder / name).write_text("{}", encoding="utf-8")
    content = bytes(range(256)) * 10
    (folder / MODEL_FILES[0]).write_bytes(content)
    return content


def test_site_without_model_runs_in_the_browser(tmp_path):
    config = build(tmp_path / "dist")
    assert config == {"engine": "browser"}
    assert json.loads((tmp_path / "dist" / "site-config.json").read_text()) == config
    assert (tmp_path / "dist" / "index.html").is_file()


def test_pipeline_archive_has_code_config_and_ontology(tmp_path):
    build(tmp_path / "dist")
    names = zipfile.ZipFile(tmp_path / "dist" / "pipeline.zip").namelist()
    for expected in (
        "bridge.py",
        "src/pipeline/orchestrator.py",
        "src/ontology/data/roles.json",
        "config/ner_labels.yaml",
        "config/priorities.yaml",
        "config/settings.yaml",
    ):
        assert expected in names


def test_model_is_split_and_can_be_rebuilt(tmp_path):
    content = _fake_model(tmp_path / "model")
    out = tmp_path / "dist"
    model = build(out, tmp_path / "model", part_bytes=1000)["model"]
    assert len(model["parts"]) == 3
    assert b"".join((out / part).read_bytes() for part in model["parts"]) == content
    assert model["bytes"] == len(content)
    assert model["maxLength"] == 256
    assert all((out / model[key]).is_file() for key in ("config", "tokenizer", "tokenizerConfig"))


def test_incomplete_model_is_ignored(tmp_path):
    _fake_model(tmp_path / "model")
    (tmp_path / "model" / "tokenizer.json").unlink()
    assert "model" not in build(tmp_path / "dist", tmp_path / "model")
    assert "model" not in build(tmp_path / "dist", tmp_path / "does-not-exist")


def test_refuses_to_replace_a_folder_it_did_not_create(tmp_path):
    (tmp_path / "notes.txt").write_text("mine")
    with pytest.raises(FileExistsError):
        build(tmp_path)
    assert (tmp_path / "notes.txt").read_text() == "mine"
