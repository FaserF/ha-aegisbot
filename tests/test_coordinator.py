from unittest.mock import patch

import aiohttp
import pytest
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import UpdateFailed
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.aegisbot.api import (
    AegisBotApiClientAuthenticationError,
    AegisBotApiClientCommunicationError,
    AegisBotApiClientError,
)
from custom_components.aegisbot.const import CONF_API_KEY, CONF_URL, DOMAIN
from custom_components.aegisbot.coordinator import (
    AegisBotDataCoordinator,
    UpdateFailedUnreachable,
)


@pytest.fixture
def mock_config_entry():
    """Mock a config entry."""
    return MockConfigEntry(
        domain=DOMAIN,
        data={CONF_URL: "http://example.com", CONF_API_KEY: "api_key"},
        entry_id="test_entry",
    )


async def test_coordinator_update_data(hass, mock_api, mock_config_entry):
    """Test coordinator update data."""
    with patch(
        "custom_components.aegisbot.coordinator.AegisBotApiClient",
        return_value=mock_api,
    ):
        coordinator = AegisBotDataCoordinator(hass, mock_config_entry)

        mock_api.async_get_data.return_value = {"status": "healthy"}
        mock_api.async_get_stats.return_value = {"data": {"protected_groups": 5}}
        mock_api.async_get_group_health.return_value = [
            {"group_id": 1, "title": "Test Group"}
        ]
        mock_api.async_get_all_locks.return_value = [
            {"group_id": 1, "locks": ["lock1"]}
        ]
        mock_api.async_get_security_intel.return_value = {"data": {"total_alerts": 10}}
        mock_api.async_get_maintenance_status.return_value = {
            "data": {"db_size_mb": 20}
        }
        mock_api.async_get_whatsapp_status.return_value = {
            "data": {"status": "connected"}
        }

        data = await coordinator._async_update_data()

        assert data["health"] == {"status": "healthy"}
        assert data["stats"] == {"protected_groups": 5}
        assert data["groups"][1]["title"] == "Test Group"
        assert data["locks"][1] == ["lock1"]
        assert data["intel"] == {"total_alerts": 10}
        assert data["maintenance"] == {"db_size_mb": 20}
        assert data["whatsapp"] == {"status": "connected"}


async def test_coordinator_update_failed(hass, mock_api, mock_config_entry):
    """Test coordinator update failed."""
    with patch(
        "custom_components.aegisbot.coordinator.AegisBotApiClient",
        return_value=mock_api,
    ):
        coordinator = AegisBotDataCoordinator(hass, mock_config_entry)
        mock_api.async_get_data.side_effect = AegisBotApiClientError("Error")

        with pytest.raises(UpdateFailed):
            await coordinator._async_update_data()


@pytest.mark.parametrize(
    "endpoint_method",
    [
        "async_get_data",
        "async_get_stats",
        "async_get_group_health",
        "async_get_all_locks",
        "async_get_security_intel",
        "async_get_maintenance_status",
        "async_get_whatsapp_status",
        "async_get_hermes_connector_config",
        "async_get_hermes_connector_analytics",
    ],
)
async def test_coordinator_sub_endpoint_401_raises_auth_failed(
    hass, mock_api, mock_config_entry, endpoint_method
):
    """Any endpoint returning 401/auth error must trigger ConfigEntryAuthFailed."""
    with patch(
        "custom_components.aegisbot.coordinator.AegisBotApiClient",
        return_value=mock_api,
    ):
        coordinator = AegisBotDataCoordinator(hass, mock_config_entry)
        mock_api.async_get_data.return_value = {"status": "healthy"}
        getattr(mock_api, endpoint_method).side_effect = (
            AegisBotApiClientAuthenticationError("401 Unauthorized")
        )

        with pytest.raises(ConfigEntryAuthFailed):
            await coordinator._async_update_data()


@pytest.mark.parametrize(
    "error",
    [
        AegisBotApiClientCommunicationError("unreachable"),
        TimeoutError("timed out"),
        aiohttp.ClientConnectionError("refused"),
    ],
)
async def test_coordinator_communication_error_raises_unreachable(
    hass, mock_api, mock_config_entry, error
):
    """Typed communication errors raise UpdateFailedUnreachable."""
    with patch(
        "custom_components.aegisbot.coordinator.AegisBotApiClient",
        return_value=mock_api,
    ):
        coordinator = AegisBotDataCoordinator(hass, mock_config_entry)
        mock_api.async_get_data.side_effect = error

        with pytest.raises(UpdateFailedUnreachable):
            await coordinator._async_update_data()


async def test_coordinator_non_comm_error_with_timeout_text_raises_update_failed(
    hass, mock_api, mock_config_entry
):
    """Non-communication errors with 'timeout' in message must NOT misclassify as unreachable."""
    with patch(
        "custom_components.aegisbot.coordinator.AegisBotApiClient",
        return_value=mock_api,
    ):
        coordinator = AegisBotDataCoordinator(hass, mock_config_entry)
        mock_api.async_get_data.side_effect = AegisBotApiClientError(
            "server timeout rule rejected payload"
        )

        with pytest.raises(UpdateFailed) as exc_info:
            await coordinator._async_update_data()
        if UpdateFailedUnreachable is not UpdateFailed:
            assert not isinstance(exc_info.value, UpdateFailedUnreachable)
