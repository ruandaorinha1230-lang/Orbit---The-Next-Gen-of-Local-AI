# SPDX-License-Identifier: GPL-3.0-only
# Derived from Nylofofin/Aurora, aurora_core/system/approval.py.
# Source: v3.2.0-beta.7, a2f581d4b3364b062fb22d87b525af5e164cc848.
"""Classify action impact and require confirmation for every mutation."""
from __future__ import annotations

from enum import StrEnum


class ActionRisk(StrEnum):
    READ_ONLY = "read_only"
    REVERSIBLE = "reversible"
    IRREVERSIBLE = "irreversible"


_READ_ONLY_ACTIONS = {
    "agenda_list",
    "agenda_nearest",
    "check_system_health",
    "get_system_info",
    "inspect_accessible_windows",
    "search_files",
}
_REVERSIBLE_ACTIONS = {
    "agenda_add",
    "create_file",
    "focus_accessible_window",
    "manage_window",
    "open_application",
    "remember_preference",
    "timer_cancel",
    "timer_pause",
    "timer_resume",
    "timer_start",
    "type_accessible_text",
    "volume_control",
}
_IRREVERSIBLE_ACTIONS = {
    "agenda_clear",
    "agenda_cancel",
    "close_application",
    "delete_file",
    "forget_preference",
    "obs_record",
    "take_screenshot",
    "type_accessible_text",
}


def classify_action(name: str, args: dict | None = None) -> ActionRisk:
    """Classify known actions; unknown actions fail closed as irreversible."""
    args = args if isinstance(args, dict) else {}
    action_name = str(name).strip()
    if action_name == "volume_control":
        return (
            ActionRisk.READ_ONLY
            if args.get("action", "status") == "status"
            else ActionRisk.REVERSIBLE
        )
    if action_name == "manage_window":
        if args.get("action") in {"maximize", "restore", "minimize"}:
            return ActionRisk.REVERSIBLE
        return ActionRisk.IRREVERSIBLE
    if action_name in _READ_ONLY_ACTIONS:
        return ActionRisk.READ_ONLY
    if action_name in _REVERSIBLE_ACTIONS:
        return ActionRisk.REVERSIBLE
    if action_name in _IRREVERSIBLE_ACTIONS:
        return ActionRisk.IRREVERSIBLE
    return ActionRisk.IRREVERSIBLE


def requires_user_approval(
    name: str,
    args: dict | None = None,
    explicit_user_request: bool = False,
) -> bool:
    """Return true for all mutable and unrecognized actions, without bypasses."""
    del explicit_user_request
    return classify_action(name, args) is not ActionRisk.READ_ONLY
