"""Tests for AegisBot fb:v2 callback format and action_buttons/copy_buttons service schema."""

from __future__ import annotations

from pathlib import Path

import yaml

from custom_components.aegisbot.notify import _build_bot_api9_markup


def test_feedback_callbacks_default_to_v2_and_support_v1() -> None:
    """Default feedback buttons use fb:up|snooze|less:<tag>; v1 keeps legacy format."""
    _, markup_v2 = _build_bot_api9_markup({"feedback": True, "tag": "deploy"}, None, None)
    cbs_v2 = [b["callback_data"] for b in markup_v2["inline_keyboard"][0]]
    assert cbs_v2 == ["fb:up:deploy", "fb:snooze:deploy", "fb:less:deploy"]

    _, markup_v1 = _build_bot_api9_markup(
        {"feedback": True, "tag": "deploy", "feedback_format": "v1"}, None, None
    )
    cbs_v1 = [b["callback_data"] for b in markup_v1["inline_keyboard"][0]]
    assert cbs_v1 == ["fb:deploy:useful", "fb:deploy:snooze_2h", "fb:deploy:less"]


def test_services_yaml_exposes_action_and_copy_buttons() -> None:
    """smart_notify and upsert_live_card declare action_buttons and copy_buttons."""
    services_path = (
        Path(__file__).resolve().parent.parent
        / "custom_components"
        / "aegisbot"
        / "services.yaml"
    )
    data = yaml.safe_load(services_path.read_text(encoding="utf-8"))
    for svc in ("smart_notify", "upsert_live_card"):
        fields = data[svc]["fields"]
        assert "action_buttons" in fields
        assert "copy_buttons" in fields
