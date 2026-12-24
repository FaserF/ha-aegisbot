"""Tests for AegisBot diagnostics redaction."""

from __future__ import annotations

from unittest.mock import MagicMock

from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.aegisbot.const import (
    CONF_API_KEY,
    CONF_WEBHOOK_ID,
    CONF_WEBHOOK_SECRET,
    DOMAIN,
)
from custom_components.aegisbot.diagnostics import async_get_config_entry_diagnostics


async def test_diagnostics_redacts_secrets(hass) -> None:
    """Ensure API key and webhook secret are redacted in diagnostics."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={
            "url": "http://example.com",
            CONF_API_KEY: "super-secret-api-key",
            CONF_WEBHOOK_ID: "wh_12345",
            CONF_WEBHOOK_SECRET: "super-secret-webhook-key",
        },
        entry_id="diag_1",
    )
    coordinator = MagicMock()
    coordinator.data = {"health": {"status": "healthy"}}
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator

    result = await async_get_config_entry_diagnostics(hass, entry)
    data = result["config_entry"]["data"]
    assert data[CONF_API_KEY] == "**REDACTED**"
    assert data[CONF_WEBHOOK_SECRET] == "**REDACTED**"
    assert data["url"] == "http://example.com"
    assert result["coordinator_data"] == {"health": {"status": "healthy"}}


def test_diagnostics_defines_issue_keys_to_redact() -> None:
    """Verify HA 2026.12+ ISSUE_KEYS_TO_REDACT includes sensitive fields."""
    from custom_components.aegisbot.diagnostics import ISSUE_KEYS_TO_REDACT

    for key in ("host", "ip", "token", "api_key", "webhook_secret", "username"):
        assert key in ISSUE_KEYS_TO_REDACT
