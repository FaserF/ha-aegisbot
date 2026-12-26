"""Diagnostics support for AegisBot."""

from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_URL
from homeassistant.core import HomeAssistant

from .const import CONF_API_KEY, CONF_WEBHOOK_SECRET, DOMAIN
from .coordinator import AegisBotDataCoordinator

REDACT_CONFIG = {
    CONF_API_KEY,
    CONF_WEBHOOK_SECRET,
    CONF_URL,
    "url",
    "host",
    "ip",
    "ip_address",
    "email",
    "phone",
    "token",
    "username",
    "allowed_chat_ids",
    "chat_id",
}
ISSUE_KEYS_TO_REDACT = {
    "host",
    "ip",
    "mac",
    "email",
    "phone",
    "token",
    "username",
    "api_key",
    "webhook_secret",
    "url",
}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ConfigEntry
) -> dict[str, Any]:
    """Return diagnostics for a config entry."""
    coordinator: AegisBotDataCoordinator = hass.data[DOMAIN][entry.entry_id]

    return {
        "config_entry": async_redact_data(entry.as_dict(), REDACT_CONFIG),
        "coordinator_data": async_redact_data(coordinator.data, REDACT_CONFIG),
    }
