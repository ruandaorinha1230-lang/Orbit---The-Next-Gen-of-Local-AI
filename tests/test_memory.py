import json

import pytest

from orbit import config
from orbit.memory import store


def test_memory_path_uses_xdg_data_not_application_directory():
    assert store.MEMORY_FILE.parent == config.DATA_DIR
    assert store.MEMORY_FILE.parent != config.APP_DIR


def test_memory_add_deduplicate_forget_and_bound_storage(tmp_path, monkeypatch):
    memory_file = tmp_path / "orbit" / "memory.json"
    monkeypatch.setattr(store, "MEMORY_FILE", memory_file)

    assert store.user_memory_update("  Prefiro   português ").startswith("Salvei")
    assert store.user_memory_update("prefiro português").startswith("Essa preferência já está")
    assert store.user_memory_load() == ["Prefiro português"]
    assert store.user_memory_update(
        "  Prefiro português ", forget=True
    ).startswith("Apaguei")
    assert store.user_memory_load() == []

    for index in range(26):
        store.user_memory_update(f"preferência {index}")
    store.user_memory_update("x" * 300)
    assert len(store.user_memory_load()) == store.MAX_PREFERENCES
    assert len(store.user_memory_load()[-1]) <= store.MAX_PREFERENCE_LENGTH
    assert memory_file.stat().st_mode & 0o777 == 0o600
    assert memory_file.parent.stat().st_mode & 0o777 == 0o700


def test_memory_rejects_corruption_without_overwriting(tmp_path, monkeypatch):
    memory_file = tmp_path / "memory.json"
    memory_file.write_text("not json", encoding="utf-8")
    monkeypatch.setattr(store, "MEMORY_FILE", memory_file)

    with pytest.raises(ValueError, match="arquivo foi preservado"):
        store.user_memory_load()
    with pytest.raises(ValueError, match="arquivo foi preservado"):
        store.user_memory_update("uma preferência")

    assert memory_file.read_text(encoding="utf-8") == "not json"


def test_memory_rejects_invalid_document_shape(tmp_path, monkeypatch):
    memory_file = tmp_path / "memory.json"
    memory_file.write_text(json.dumps({"preferences": "not a list"}), encoding="utf-8")
    monkeypatch.setattr(store, "MEMORY_FILE", memory_file)

    with pytest.raises(ValueError, match="memória local é inválida"):
        store.user_memory_load()
