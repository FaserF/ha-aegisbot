"""Tests for AegisBot Webhook receiver, authentication, and event whitelist."""

from __future__ import annotations

import hashlib
import hmac
import json
from unittest.mock import AsyncMock, MagicMock, patch

from homeassistant.components import webhook
from homeassistant.core import callback
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.aegisbot.const import (
    CONF_WEBHOOK_ID,
    CONF_WEBHOOK_SECRET,
    DOMAIN,
    EVENT_AEGISBOT_CALLBACK,
    EVENT_AEGISBOT_COMMAND,
    EVENT_AEGISBOT_POLL_ANSWER,
    WEBHOOK_SECRET_HEADER,
    WEBHOOK_SIGNATURE_HEADER,
)


def _signed_request(payload: dict, secret: str, use_hmac: bool = True) -> MagicMock:
    """Build a mock aiohttp request with valid HMAC or secret header."""
    raw = json.dumps(payload).encode("utf-8")
    req = MagicMock()
    req.method = "POST"
    req.read = AsyncMock(return_value=raw)
    if use_hmac:
        sig = hmac.new(secret.encode("utf-8"), raw, hashlib.sha256).hexdigest()
        req.headers = {WEBHOOK_SIGNATURE_HEADER: f"sha256={sig}"}
    else:
        req.headers = {WEBHOOK_SECRET_HEADER: secret}
    return req


async def _setup_webhook_entry(hass, webhook_id: str, secret: str) -> MockConfigEntry:
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={
            "url": "http://127.0.0.1:8077",
            "api_key": "test_key",
            CONF_WEBHOOK_ID: webhook_id,
            CONF_WEBHOOK_SECRET: secret,
        },
        entry_id="test_entry_1",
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
            "custom_components.aegisbot.coordinator.AegisBotApiClient.async_get_maintenance_status",
            return_value={},
        ),
        patch(
            "custom_components.aegisbot.coordinator.AegisBotApiClient.async_get_whatsapp_status",
            return_value={},
        ),
        patch(
            "custom_components.aegisbot.coordinator.AegisBotApiClient.async_register_ha_webhook",
            return_value={"success": True},
        ),
        patch(
            "custom_components.aegisbot.coordinator.AegisBotApiClient.async_telegram_get_allowed_chats",
            return_value=[],
        ),
    ):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
    return entry


async def test_webhook_event_dispatch(hass):
    """Test receiving authenticated webhook events and firing HA events."""
    webhook_id = "crypto_wh_test_id_123"
    secret = "super_secret_token_value"
    await _setup_webhook_entry(hass, webhook_id, secret)

    events_command: list[dict] = []
    events_callback: list[dict] = []
    events_poll: list[dict] = []

    @callback
    def on_cmd(event):
        events_command.append(event.data)

    @callback
    def on_cb(event):
        events_callback.append(event.data)

    @callback
    def on_poll_ans(event):
        events_poll.append(event.data)

    hass.bus.async_listen(EVENT_AEGISBOT_COMMAND, on_cmd)
    hass.bus.async_listen(EVENT_AEGISBOT_CALLBACK, on_cb)
    hass.bus.async_listen(EVENT_AEGISBOT_POLL_ANSWER, on_poll_ans)

    # 1. HMAC-signed command event
    resp = await webhook.async_handle_webhook(
        hass,
        webhook_id,
        _signed_request(
            {
                "event_type": EVENT_AEGISBOT_COMMAND,
                "event_data": {
                    "command": "/meeting",
                    "args": ["tomorrow"],
                    "chat_id": -100123,
                },
            },
            secret,
            use_hmac=True,
        ),
    )
    assert resp.status == 200
    assert len(events_command) == 1
    assert events_command[0]["command"] == "/meeting"

    # 2. Shared-secret header callback event
    resp_cb = await webhook.async_handle_webhook(
        hass,
        webhook_id,
        _signed_request(
            {
                "event_type": EVENT_AEGISBOT_CALLBACK,
                "event_data": {
                    "id": "cb_99",
                    "data": "turn_on_light",
                    "chat_id": -100123,
                },
            },
            secret,
            use_hmac=False,
        ),
    )
    assert resp_cb.status == 200
    assert len(events_callback) == 1
    assert events_callback[0]["data"] == "turn_on_light"

    # 3. Poll answer event
    resp_poll = await webhook.async_handle_webhook(
        hass,
        webhook_id,
        _signed_request(
            {
                "event_type": EVENT_AEGISBOT_POLL_ANSWER,
                "event_data": {"poll_id": "p1", "option_ids": [0], "user_id": 42},
            },
            secret,
        ),
    )
    assert resp_poll.status == 200
    assert len(events_poll) == 1
    assert events_poll[0]["user_id"] == 42


async def test_webhook_rejects_unauthorized_and_disallowed_events(hass):
    """Test webhook rejects missing/bad auth with 401 and non-whitelisted events with 403."""
    webhook_id = "crypto_wh_test_id_sec"
    secret = "expected_secret_xyz"
    await _setup_webhook_entry(hass, webhook_id, secret)

    # Missing auth -> 401
    bad_req = MagicMock()
    bad_req.method = "POST"
    bad_req.read = AsyncMock(return_value=b'{"event_type":"aegisbot_text"}')
    bad_req.headers = {}
    resp_unauth = await webhook.async_handle_webhook(hass, webhook_id, bad_req)
    assert resp_unauth.status == 401

    # Invalid signature -> 401
    resp_bad_sig = await webhook.async_handle_webhook(
        hass,
        webhook_id,
        _signed_request({"event_type": EVENT_AEGISBOT_COMMAND}, "wrong_secret"),
    )
    assert resp_bad_sig.status == 401

    # Disallowed arbitrary HA event -> 403
    arbitrary_events: list = []

    @callback
    def on_arbitrary(event):
        arbitrary_events.append(event)

    hass.bus.async_listen("call_service", on_arbitrary)
    resp_forbidden = await webhook.async_handle_webhook(
        hass,
        webhook_id,
        _signed_request({"event_type": "call_service", "event_data": {}}, secret),
    )
    assert resp_forbidden.status == 403
    assert arbitrary_events == []
