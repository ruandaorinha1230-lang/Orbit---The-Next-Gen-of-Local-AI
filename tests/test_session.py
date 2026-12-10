import json
import re
import unicodedata

import pytest

from orbit import config
from orbit import session as session_module
from orbit.session import ConversationSession


def test_session_tracks_bounded_history_summary_facts_and_topics(tmp_path):
    session_path = tmp_path / "orbit" / "session.json"
    session = ConversationSession(session_path, assistant_name="Orbit")
    session.record_exchange("Eu moro em Lisboa e gosto de astronomia", "Anotado.")
    session.record_exchange("Vamos estudar astronomia estelar", "Vamos.")
    session.record_exchange("Quero continuar astronomia estelar", "Claro.")
    session.record_exchange("Mais uma conversa sobre astronomia estelar", "Combinado.")

    assert len(session.data["history"]) == 6
    assert len(session.data["summary"].splitlines()) == 1
    assert session.data["facts"] == ["Eu moro em Lisboa e gosto de astronomia"]
    assert session.data["topic_counts"]["astronomia"] == 4
    assert "Orbit: Anotado." in session.data["summary"]
    assert "Termos recorrentes" in session.prompt_context()

    restored = ConversationSession(session_path)
    assert restored.load() == session.data["history"]
    assert restored.data["facts"] == session.data["facts"]
    assert session_path.stat().st_mode & 0o777 == 0o600


def test_session_bounds_exchange_text_and_persisted_records(tmp_path):
    session = ConversationSession(tmp_path / "session.json", assistant_name="Orbit")
    session.record_exchange("a" * 900, "b" * 1400)

    assert len(session.data["history"][0]["content"]) == 700
    assert len(session.data["history"][1]["content"]) == 1200

    raw = json.loads(session.path.read_text(encoding="utf-8"))
    raw["history"] = [
        {"role": "user", "content": "c" * 1500},
        {"role": "other", "content": "ignored"},
    ] * 5
    session.path.write_text(json.dumps(raw), encoding="utf-8")

    history = session.load()
    assert len(history) == 5
    assert all(len(item["content"]) <= 1200 for item in history)


def test_session_rejects_corruption_without_overwriting(tmp_path):
    session_path = tmp_path / "session.json"
    session_path.write_text("{broken", encoding="utf-8")
    session = ConversationSession(session_path, assistant_name="Orbit")

    with pytest.raises(ValueError, match="arquivo foi preservado"):
        session.load()

    assert session_path.read_text(encoding="utf-8") == "{broken"


def test_session_default_path_is_under_xdg_data_directory():
    session = ConversationSession(assistant_name="Orbit")
    assert session.path == config.DATA_DIR / "conversation-session.json"
    assert session.path.parent != config.APP_DIR


def test_session_summary_uses_configured_assistant_name(tmp_path, monkeypatch):
    monkeypatch.setattr(
        session_module, "settings_load", lambda: {"assistant_name": "Lyra"}
    )
    session = ConversationSession(tmp_path / "session.json")
    for index in range(4):
        session.record_exchange(f"conversa {index}", f"resposta {index}")

    assert "Lyra: resposta 0" in session.data["summary"]


def test_long_repeated_personal_fact_is_deduplicated_after_truncation(tmp_path):
    session = ConversationSession(tmp_path / "session.json", assistant_name="Orbit")
    prefix = "Eu moro em Lisboa "
    fact = prefix + "x" * (300 - len(prefix))

    session.record_exchange(fact, "Anotado.")
    session.record_exchange(fact, "Anotado novamente.")

    assert len(session.data["facts"]) == 1
    assert session.data["facts"] == [fact[:240]]


@pytest.mark.parametrize(
    ("value", "aurora_result", "orbit_result"),
    [
        ("  ÁRVORE\tÇÃO ", "arvore cao", "arvore cao"),
        ("Olá, MUNDO!", "ola, mundo!", "ola mundo"),
        ("Coração / AÇÃO?", "coracao / acao?", "coracao acao"),
        ("MAÇÃ; ça", "maca; ca", "maca ca"),
    ],
)
def test_word_normalization_against_aurora(value, aurora_result, orbit_result):
    aurora_result_actual = re.sub(
        r"\s+",
        " ",
        unicodedata.normalize("NFKD", str(value))
        .encode("ascii", "ignore")
        .decode("ascii")
        .casefold(),
    ).strip()

    assert aurora_result_actual == aurora_result
    assert session_module._normalize_words(value) == orbit_result
