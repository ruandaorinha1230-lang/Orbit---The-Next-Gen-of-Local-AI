# SPDX-License-Identifier: GPL-3.0-only
# Derived from Nylofofin/Aurora, aurora_core/memory.py.
# Source: v3.2.0-beta.7, a2f581d4b3364b062fb22d87b525af5e164cc848.
"""Private, bounded user preferences stored in the XDG data directory."""
from __future__ import annotations

import json
import os
import threading
import unicodedata

from ..config import DATA_DIR

MEMORY_FILE = DATA_DIR / "memory.json"
MEMORY_LOCK = threading.Lock()
MAX_PREFERENCES = 24
MAX_PREFERENCE_LENGTH = 240


def _read_preferences() -> list[str]:
    try:
        os.chmod(MEMORY_FILE, 0o600)
        data = json.loads(MEMORY_FILE.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return []
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("Não consegui ler a memória local; o arquivo foi preservado.") from exc

    if not isinstance(data, dict) or not isinstance(data.get("preferences", []), list):
        raise ValueError("A memória local é inválida; o arquivo foi preservado.")
    return [
        str(item)[:MAX_PREFERENCE_LENGTH]
        for item in data.get("preferences", [])
        if str(item).strip()
    ][-MAX_PREFERENCES:]


def user_memory_load() -> list[str]:
    """Load up to 24 remembered preferences; report corrupt storage explicitly."""
    with MEMORY_LOCK:
        return _read_preferences()


def user_memory_update(preference: object, forget: bool = False) -> str:
    """Add or forget one preference and atomically persist the bounded list."""
    clean = " ".join(str(preference).split()).strip()[:MAX_PREFERENCE_LENGTH]
    if not clean:
        return "Não encontrei uma preferência para salvar."

    with MEMORY_LOCK:
        values = _read_preferences()
        if forget:
            key = unicodedata.normalize("NFKD", clean).casefold()
            remaining = [
                value for value in values
                if unicodedata.normalize("NFKD", value).casefold() != key
            ]
            if len(remaining) == len(values):
                return "Não encontrei essa preferência salva."
            values = remaining
            message = "Apaguei essa preferência da memória local."
        else:
            key = unicodedata.normalize("NFKD", clean).casefold()
            if any(
                unicodedata.normalize("NFKD", value).casefold() == key
                for value in values
            ):
                return "Essa preferência já está salva."
            values = (values + [clean])[-MAX_PREFERENCES:]
            message = "Salvei essa preferência localmente para as próximas conversas."

        MEMORY_FILE.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        os.chmod(MEMORY_FILE.parent, 0o700)
        temporary = MEMORY_FILE.with_suffix(".tmp")
        fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as output:
            json.dump({"preferences": values}, output, ensure_ascii=False, indent=2)
            output.write("\n")
            output.flush()
            os.fsync(output.fileno())
        os.replace(temporary, MEMORY_FILE)
        os.chmod(MEMORY_FILE, 0o600)
        return message
