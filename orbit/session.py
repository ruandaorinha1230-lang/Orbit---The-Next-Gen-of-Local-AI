# SPDX-License-Identifier: GPL-3.0-only
# Derived from Nylofofin/Aurora, aurora_core/session.py.
# Source: v3.2.0-beta.7, a2f581d4b3364b062fb22d87b525af5e164cc848.
"""Private, bounded persistence for recent conversation context."""
from __future__ import annotations

import json
import os
import re
import unicodedata
import uuid
from pathlib import Path

from .config import DATA_DIR, settings_load

SESSION_FILE = DATA_DIR / "conversation-session.json"
_STOP_WORDS = {
    "agora", "ainda", "algo", "algum", "alguma", "alguns", "algumas", "aqui",
    "assim", "ate", "cada", "como", "com", "da", "das", "de", "dela", "dele",
    "depois", "do", "dos", "e", "ela", "elas", "ele", "eles", "em", "essa",
    "essas", "esse", "esses", "esta", "estao", "estar", "este", "estes", "eu",
    "foi", "for", "isso", "isto", "ja", "mais", "mas", "me", "mesmo", "meu",
    "minha", "muito", "na", "nas", "nem", "no", "nos", "o", "os", "ou", "para",
    "pela", "pelo", "por", "porque", "que", "qual", "quando", "quanto", "se",
    "sem", "ser", "seu", "sua", "tambem", "tem", "ter", "um", "uma", "umas",
    "uns", "voce",
}
_PERSONAL_FACT = re.compile(
    r"^(?:eu\s+(?:sou|moro|trabalho|estudo|tenho|gosto|prefiro|me chamo)\b|"
    r"meu nome [eé]\b|minha profiss[aã]o [eé]\b)"
)


def _normalize_words(value: object) -> str:
    normalized = unicodedata.normalize("NFKD", str(value)).casefold()
    without_marks = "".join(char for char in normalized if not unicodedata.combining(char))
    return " ".join(re.findall(r"[a-z0-9]+", without_marks))


def _empty_session() -> dict:
    return {
        "version": 1,
        "session_id": uuid.uuid4().hex,
        "active": True,
        "history": [],
        "summary": "",
        "facts": [],
        "topic_counts": {},
    }


class ConversationSession:
    def __init__(
        self,
        path: str | os.PathLike[str] | None = None,
        assistant_name: str | None = None,
    ):
        self.path = Path(path) if path is not None else SESSION_FILE
        configured_name = (
            settings_load().get("assistant_name", "Orbit")
            if assistant_name is None
            else assistant_name
        )
        self.assistant_name = " ".join(str(configured_name or "Orbit").split())[:80] or "Orbit"
        self.data = _empty_session()

    def load(self) -> list[dict[str, str]]:
        try:
            os.chmod(self.path, 0o600)
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            self.data = _empty_session()
            return self.data["history"]
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValueError("Não consegui ler a sessão local; o arquivo foi preservado.") from exc
        if not isinstance(data, dict) or data.get("version") != 1:
            raise ValueError("A sessão local é inválida; o arquivo foi preservado.")

        fresh = _empty_session()
        history = data.get("history", [])
        facts = data.get("facts", [])
        topic_counts = data.get("topic_counts", {})
        if not isinstance(history, list):
            raise ValueError("O histórico da sessão local é inválido; o arquivo foi preservado.")
        if not isinstance(facts, list):
            raise ValueError("Os fatos da sessão local são inválidos; o arquivo foi preservado.")
        if not isinstance(topic_counts, dict):
            raise ValueError("Os temas da sessão local são inválidos; o arquivo foi preservado.")

        fresh.update({
            "session_id": str(data.get("session_id") or fresh["session_id"])[:64],
            "active": bool(data.get("active", True)),
            "history": [
                {"role": item["role"], "content": item["content"][:1200]}
                for item in history
                if isinstance(item, dict)
                and item.get("role") in ("user", "assistant")
                and isinstance(item.get("content"), str)
            ][-6:],
            "summary": str(data.get("summary") or "")[-1200:],
            "facts": [item[:240] for item in facts if isinstance(item, str)][-24:],
            "topic_counts": self._load_topic_counts(topic_counts),
        })
        self.data = fresh
        return list(fresh["history"])

    @staticmethod
    def _load_topic_counts(topic_counts: dict) -> dict[str, int]:
        result = {}
        for key, value in topic_counts.items():
            if not isinstance(key, str) or not key.isalpha():
                continue
            try:
                count = int(value)
            except (TypeError, ValueError):
                continue
            if count > 0:
                result[key[:40]] = min(1000, count)
        return result

    def start_new(self) -> None:
        self.data["session_id"] = uuid.uuid4().hex
        self.data["active"] = True
        self.data["history"] = []
        self.save()

    def close(self) -> None:
        self.data["active"] = False
        self.save()

    def record_exchange(self, user_text: object, assistant_text: object) -> None:
        user_text = " ".join(str(user_text).split())[:700]
        assistant_text = " ".join(str(assistant_text).split())[:1200]
        if not user_text or not assistant_text:
            return

        history = self.data["history"]
        history.extend((
            {"role": "user", "content": user_text},
            {"role": "assistant", "content": assistant_text},
        ))
        while len(history) > 6:
            old_user = history.pop(0)
            old_assistant = history.pop(0) if history else {"content": ""}
            line = (
                f'Pessoa: {str(old_user.get("content", ""))[:120]} | '
                f'{self.assistant_name}: {str(old_assistant.get("content", ""))[:120]}'
            )
            summary_lines = (self.data["summary"].splitlines() + [line])[-6:]
            self.data["summary"] = "\n".join(summary_lines)[-1200:]

        if _PERSONAL_FACT.search(_normalize_words(user_text)):
            facts = self.data["facts"]
            fact = user_text[:240]
            normalized_fact = _normalize_words(fact)
            existing_facts = {
                _normalize_words(str(saved_fact)[:240])
                for saved_fact in facts
            }
            if normalized_fact not in existing_facts:
                facts.append(fact)
            self.data["facts"] = facts[-24:]

        counts = self.data["topic_counts"]
        words = {
            word for word in re.findall(r"[a-z0-9]{4,}", _normalize_words(user_text))
            if word not in _STOP_WORDS
        }
        for word in words:
            counts[word] = min(1000, int(counts.get(word, 0)) + 1)
        if len(counts) > 100:
            keep = sorted(counts, key=counts.get, reverse=True)[:100]
            self.data["topic_counts"] = {word: counts[word] for word in keep}
        self.save()

    def prompt_context(self) -> str:
        lines = []
        if self.data["summary"]:
            lines.append("Resumo curto de conversas anteriores, baseado no histórico local:")
            lines.append(self.data["summary"])
        if self.data["facts"]:
            lines.append("Afirmações pessoais feitas explicitamente pela pessoa:")
            lines.append("; ".join(self.data["facts"][-8:]))
        topics = sorted(
            ((word, count) for word, count in self.data["topic_counts"].items() if count > 1),
            key=lambda item: (-item[1], item[0]),
        )[:8]
        if topics:
            lines.append("Termos recorrentes nas conversas: " + ", ".join(word for word, _ in topics))
        return "\n".join(lines)

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        os.chmod(self.path.parent, 0o700)
        temporary = self.path.with_suffix(".tmp")
        fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as output:
            json.dump(self.data, output, ensure_ascii=False, indent=2)
            output.write("\n")
            output.flush()
            os.fsync(output.fileno())
        os.replace(temporary, self.path)
        os.chmod(self.path, 0o600)
