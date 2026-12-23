"""Tests for AegisBot reauthentication and reconfiguration flows."""

from __future__ import annotations

from unittest.mock import patch

import pytest
from homeassistant import data_entry_flow
from homeassistant.const import CONF_URL
from homeassistant.exceptions import ConfigEntryAuthFailed
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.aegisbot.api import AegisBotApiClientAuthenticationError
from custom_components.aegisbot.config_flow import InvalidAuth
from custom_components.aegisbot.const import CONF_API_KEY, DOMAIN
from custom_components.aegisbot.coordinator import AegisBotDataCoordinator


async def test_coordinator_raises_auth_failed_on_401(hass, mock_api) -> None:
    """Coordinator raises ConfigEntryAuthFailed when health returns 401/403."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={CONF_URL: "http://example.com", CONF_API_KEY: "bad_key"},
        entry_id="auth_1",
    )
    entry.add_to_hass(hass)
    mock_api.async_get_data.side_effect = AegisBotApiClientAuthenticationError(
        "Invalid credentials"
    )
    with patch(
        "custom_components.aegisbot.coordinator.AegisBotApiClient",
        return_value=mock_api,
    ):
        coordinator = AegisBotDataCoordinator(hass, entry)
        with pytest.raises(ConfigEntryAuthFailed):
            await coordinator._async_update_data()


async def test_reauth_flow_success_and_invalid_auth(hass) -> None:
    """Test reauth flow handles invalid auth error and succeeds with new key."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={CONF_URL: "http://example.com", CONF_API_KEY: "old_key"},
        entry_id="reauth_1",
    )
    entry.add_to_hass(hass)

    result = await entry.start_reauth_flow(hass)
    assert result["type"] == data_entry_flow.FlowResultType.FORM
    assert result["step_id"] == "reauth_confirm"

    with patch(
        "custom_components.aegisbot.config_flow.validate_input",
        side_effect=InvalidAuth,
    ):
        bad = await hass.config_entries.flow.async_configure(
            result["flow_id"], {CONF_API_KEY: "still_bad"}
        )
        assert bad["type"] == data_entry_flow.FlowResultType.FORM
        assert bad["errors"] == {"base": "invalid_auth"}

    with (
        patch(
            "custom_components.aegisbot.config_flow.validate_input",
            return_value={"title": "http://example.com"},
        ),
        patch("custom_components.aegisbot.async_setup_entry", return_value=True),
    ):
        ok = await hass.config_entries.flow.async_configure(
            result["flow_id"], {CONF_API_KEY: "new_good_key"}
        )
        await hass.async_block_till_done()
    assert ok["type"] == data_entry_flow.FlowResultType.ABORT
    assert ok["reason"] == "reauth_successful"
    assert entry.data[CONF_API_KEY] == "new_good_key"


async def test_reconfigure_flow_success(hass) -> None:
    """Test reconfigure flow updates URL and API key."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={CONF_URL: "http://old.example.com", CONF_API_KEY: "old_key"},
        entry_id="reconf_1",
    )
    entry.add_to_hass(hass)

    result = await entry.start_reconfigure_flow(hass)
    assert result["type"] == data_entry_flow.FlowResultType.FORM
    assert result["step_id"] == "reconfigure"

    with (
        patch(
            "custom_components.aegisbot.config_flow.validate_input",
            return_value={"title": "http://new.example.com"},
        ),
        patch("custom_components.aegisbot.async_setup_entry", return_value=True),
    ):
        ok = await hass.config_entries.flow.async_configure(
            result["flow_id"],
            {CONF_URL: "http://new.example.com/", CONF_API_KEY: "new_key"},
        )
        await hass.async_block_till_done()
    assert ok["type"] == data_entry_flow.FlowResultType.ABORT
    assert ok["reason"] == "reconfigure_successful"
    assert entry.data[CONF_URL] == "http://new.example.com"
    assert entry.data[CONF_API_KEY] == "new_key"
