import json

import pytest

from orbit import config


def test_settings_load_defaults_without_creating_a_file(tmp_path, monkeypatch):
    settings_path = tmp_path / "config" / "settings.json"
    monkeypatch.setattr(config, "APP_CONFIG", settings_path)

    settings = config.settings_load()

    assert settings == config.DEFAULTS
    assert not settings_path.exists()


def test_settings_load_normalizes_values(tmp_path, monkeypatch):
    settings_path = tmp_path / "settings.json"
    settings_path.write_text(json.dumps({
        "assistant_name": "  Orbit   Local ",
        "assistant_personality": ["invalid"],
        "response_detail": "unknown",
        "conversation_tone": 180,
        "custom_instructions": " " + "x" * 300 + " ",
    }), encoding="utf-8")
    monkeypatch.setattr(config, "APP_CONFIG", settings_path)

    settings = config.settings_load()

    assert settings["assistant_name"] == "Orbit Local"
    assert settings["assistant_personality"] == "companion"
    assert settings["response_detail"] == "balanced"
    assert settings["conversation_tone"] == 100
    assert len(settings["custom_instructions"]) == 240


def test_settings_load_preserves_invalid_file(tmp_path, monkeypatch):
    settings_path = tmp_path / "settings.json"
    settings_path.write_text("{invalid", encoding="utf-8")
    monkeypatch.setattr(config, "APP_CONFIG", settings_path)

    with pytest.raises(ValueError, match="arquivo foi preservado"):
        config.settings_load()

    assert settings_path.read_text(encoding="utf-8") == "{invalid"


def test_settings_save_atomically_sets_private_file_mode(tmp_path, monkeypatch):
    settings_path = tmp_path / "config" / "settings.json"
    monkeypatch.setattr(config, "APP_CONFIG", settings_path)

    config.settings_save({"assistant_name": "Orbit"})

    assert json.loads(settings_path.read_text(encoding="utf-8")) == {
        "assistant_name": "Orbit",
    }
    assert settings_path.stat().st_mode & 0o777 == 0o600
    assert settings_path.parent.stat().st_mode & 0o777 == 0o700
    assert not settings_path.with_suffix(".tmp").exists()
