"""Local system policies."""

from .approval import ActionRisk, classify_action, requires_user_approval

__all__ = ["ActionRisk", "classify_action", "requires_user_approval"]
