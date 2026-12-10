import pytest

from orbit.system.approval import ActionRisk, classify_action, requires_user_approval


@pytest.mark.parametrize(
    ("name", "args", "risk"),
    [
        ("get_system_info", {}, ActionRisk.READ_ONLY),
        ("volume_control", {"action": "status"}, ActionRisk.READ_ONLY),
        ("open_application", {}, ActionRisk.REVERSIBLE),
        ("remember_preference", {}, ActionRisk.REVERSIBLE),
        ("manage_window", {"action": "maximize"}, ActionRisk.REVERSIBLE),
        ("close_application", {}, ActionRisk.IRREVERSIBLE),
        ("type_accessible_text", {}, ActionRisk.IRREVERSIBLE),
        ("manage_window", {"action": "close"}, ActionRisk.IRREVERSIBLE),
        ("some_future_action", {}, ActionRisk.IRREVERSIBLE),
    ],
)
def test_action_risk_classification(name, args, risk):
    assert classify_action(name, args) is risk
    assert requires_user_approval(name, args) is (risk is not ActionRisk.READ_ONLY)


def test_explicit_user_request_never_bypasses_mutation_confirmation():
    assert requires_user_approval("create_file", {}, explicit_user_request=True)
    assert requires_user_approval("create_file", {}, explicit_user_request=False)


@pytest.mark.parametrize(
    "name",
    [
        "agenda_add", "agenda_cancel", "agenda_clear", "close_application",
        "create_file", "delete_file", "focus_accessible_window", "forget_preference",
        "manage_window", "obs_record", "open_application", "open_url",
        "remember_preference",
        "take_screenshot", "timer_cancel", "timer_pause", "timer_resume",
        "timer_start", "type_accessible_text",
    ],
)
def test_every_known_mutating_action_requires_confirmation(name):
    assert requires_user_approval(name, {})


@pytest.mark.parametrize("name", ["inspect_accessible_windows", "search_files"])
def test_read_only_window_inspection_and_file_search_need_no_confirmation(name):
    assert not requires_user_approval(name, {})


def test_volume_control_requires_confirmation_except_for_status():
    assert not requires_user_approval("volume_control", {"action": "status"})
    assert requires_user_approval("volume_control", {"action": "set"})
