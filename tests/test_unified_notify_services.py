"""Tests for unified AegisBot smart_notify, upsert_live_card, and send_checklist services."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import AsyncMock, patch

from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.aegisbot.const import DOMAIN


async def _setup_entry(hass) -> MockConfigEntry:
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={"url": "http://127.0.0.1:8077", "api_key": "test_key"},
        entry_id="test_unified_notify_entry",
    )
    entry.add_to_hass(hass)
    with (
        patch(
            "custom_components.aegisbot.coordinator.AegisBotApiClient.async_get_data",
            return_value={"status": "healthy"},
        ),
        patch(
            "custom_components.aegisbot.coordinator.AegisBotApiClient.async_get_stats",
            return_value={"data": {}},
        ),
        patch(
            "custom_components.aegisbot.coordinator.AegisBotApiClient.async_get_all_locks",
            return_value=[],
        ),
        patch(
            "custom_components.aegisbot.coordinator.AegisBotApiClient.async_get_group_health",
            return_value=[],
        ),
        patch(
            "custom_components.aegisbot.coordinator.AegisBotApiClient.async_get_security_intel",
            return_value={},
        ),
        patch(
            "custom_components.aegisbot.coordinator.AegisBotApiClient.async_register_ha_webhook",
            return_value={"success": True},
        ),
        patch(
            "custom_components.aegisbot.coordinator.AegisBotApiClient.async_telegram_get_allowed_chats",
            return_value=[-100123],
        ),
    ):
        await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
    return entry


async def test_unified_notify_services(hass) -> None:
    """Verify smart_notify, upsert_live_card, and send_checklist service calls."""
    entry = await _setup_entry(hass)
    coordinator = hass.data[DOMAIN][entry.entry_id]

    coordinator.api.async_hermes_smart_notify = AsyncMock(
        return_value={"ok": True, "attention_tier": "urgent", "message_id": 101}
    )
    coordinator.api.async_hermes_upsert_live_card = AsyncMock(
        return_value={"ok": True, "method": "editMessageText", "message_id": 202}
    )
    coordinator.api.async_hermes_send_checklist = AsyncMock(
        return_value={"ok": True, "topic_slug": "qa"}
    )

    assert hass.services.has_service(DOMAIN, "smart_notify")
    assert hass.services.has_service(DOMAIN, "upsert_live_card")
    assert hass.services.has_service(DOMAIN, "send_checklist")

    notify_resp = await hass.services.async_call(
        DOMAIN,
        "smart_notify",
        {
            "title": "Outage",
            "message": "Database unreachable",
            "topic": "infra",
            "attention_tier": "urgent",
            "expandable_details": "stack trace",
        },
        blocking=True,
        return_response=True,
    )
    assert notify_resp["success"] is True
    assert notify_resp["attention_tier"] == "urgent"
    coordinator.api.async_hermes_smart_notify.assert_awaited_once()

    card_resp = await hass.services.async_call(
        DOMAIN,
        "upsert_live_card",
        {
            "card_key": "deploy:prod",
            "title": "Deploy",
            "message": "Healthy",
            "topic": "infra",
            "disable_notification": True,
        },
        blocking=True,
        return_response=True,
    )
    assert card_resp["success"] is True
    assert card_resp["method"] == "editMessageText"
    coordinator.api.async_hermes_upsert_live_card.assert_awaited_once()

    cl_resp = await hass.services.async_call(
        DOMAIN,
        "send_checklist",
        {
            "title": "QA Gate",
            "tasks": ["Lint", {"text": "Unit Tests", "is_done": True}],
            "topic": "qa",
        },
        blocking=True,
        return_response=True,
    )
    assert cl_resp["success"] is True
    assert cl_resp["topic_slug"] == "qa"
    coordinator.api.async_hermes_send_checklist.assert_awaited_once()


def test_manifest_pins_faserf_ha_templates_v9_2_1() -> None:
    """Ensure manifest.json pins faserf-ha-templates to v9.2.1."""
    manifest_path = (
        Path(__file__).resolve().parents[1]
        / "custom_components"
        / "aegisbot"
        / "manifest.json"
    )
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    expected = (
        "faserf-ha-templates@https://github.com/FaserF/repo-template/"
        "releases/download/v9.2.1/faserf_ha_templates-9.2.1-py3-none-any.whl"
    )
    assert expected in manifest["requirements"]
