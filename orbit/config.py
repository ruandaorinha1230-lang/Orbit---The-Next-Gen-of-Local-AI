# SPDX-License-Identifier: GPL-3.0-only
# Derived from Nylofofin/Aurora, aurora_core/config.py.
# Source: v3.2.0-beta.7, a2f581d4b3364b062fb22d87b525af5e164cc848.
"""XDG paths and local settings for Orbit."""
from __future__ import annotations

import json
import os
import threading
from pathlib import Path

APP_NAME = "orbit"
APP_DIR = Path(__file__).resolve().parent.parent
CONFIG_DIR = Path(
    os.environ.get("XDG_CONFIG_HOME", str(Path.home() / ".config"))
).expanduser() / APP_NAME
APP_CONFIG = CONFIG_DIR / "settings.json"
DATA_DIR = Path(
    os.environ.get("XDG_DATA_HOME", str(Path.home() / ".local" / "share"))
).expanduser() / APP_NAME

DEFAULTS = {
    "assistant_name": "Orbit",
    "user_name": "",
    "assistant_personality": "companion",
    "conversation_tone": 55,
    "response_detail": "balanced",
    "custom_instructions": "",
}

_PERSONALITIES = {"companion", "direct", "playful", "formal"}
_RESPONSE_DETAILS = {"concise", "balanced", "detailed"}
_SETTINGS_SAVE_LOCK = threading.RLock()


def settings_load() -> dict:
    """Load and normalize local settings without overwriting invalid data."""
    try:
        data = json.loads(APP_CONFIG.read_text(encoding="utf-8"))
    except FileNotFoundError:
        data = {}
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("Não consegui ler as configurações locais; o arquivo foi preservado.") from exc

    if not isinstance(data, dict):
        raise ValueError("As configurações locais são inválidas; o arquivo foi preservado.")

    result = {**DEFAULTS, **data}
    if not isinstance(result["assistant_personality"], str) or (
        result["assistant_personality"] not in _PERSONALITIES
    ):
        result["assistant_personality"] = DEFAULTS["assistant_personality"]
    if not isinstance(result["response_detail"], str) or (
        result["response_detail"] not in _RESPONSE_DETAILS
    ):
        result["response_detail"] = DEFAULTS["response_detail"]

    try:
        result["conversation_tone"] = max(
            0, min(100, int(result["conversation_tone"]))
        )
    except (TypeError, ValueError):
        result["conversation_tone"] = DEFAULTS["conversation_tone"]

    result["assistant_name"] = " ".join(
        str(result.get("assistant_name") or DEFAULTS["assistant_name"]).split()
    )[:80] or DEFAULTS["assistant_name"]
    result["user_name"] = " ".join(str(result.get("user_name") or "").split())[:80]
    result["custom_instructions"] = " ".join(
        str(result.get("custom_instructions") or "").split()
    )[:240]
    return result


def settings_save(data: dict) -> None:
    """Atomically save settings with user-only permissions."""
    if not isinstance(data, dict):
        raise TypeError("As configurações precisam ser um objeto.")

    with _SETTINGS_SAVE_LOCK:
        APP_CONFIG.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        os.chmod(APP_CONFIG.parent, 0o700)
        temporary = APP_CONFIG.with_suffix(".tmp")
        fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as output:
            json.dump(dict(data), output, ensure_ascii=False, indent=2)
            output.write("\n")
            output.flush()
            os.fsync(output.fileno())
        os.replace(temporary, APP_CONFIG)
        os.chmod(APP_CONFIG, 0o600)
