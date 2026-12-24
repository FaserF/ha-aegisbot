"""Tests for AegisBot config flow."""

from unittest.mock import patch

from homeassistant import data_entry_flow
from homeassistant.const import CONF_URL

from custom_components.aegisbot.config_flow import CannotConnect, InvalidAuth
from custom_components.aegisbot.const import CONF_API_KEY, DOMAIN


def _privacy_input(result: dict) -> dict:
    """Return privacy acknowledgement payload only when the schema requires it."""
    schema = result.get("data_schema")
    keys = {getattr(k, "schema", k) for k in getattr(schema, "schema", {})}
    return {"privacy_accepted": True} if "privacy_accepted" in keys else {}


async def test_flow_user_init(hass):
    """Test the user step."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": "user"}
    )
    assert result["type"] == data_entry_flow.FlowResultType.FORM
    assert result["step_id"] == "user"


async def test_flow_user_success(hass, mock_api):
    """Test the user step success."""
    with patch(
        "custom_components.aegisbot.config_flow.AegisBotApiClient",
        return_value=mock_api,
    ):
        mock_api.async_get_data.return_value = {"status": "healthy"}

        result = await hass.config_entries.flow.async_init(
            DOMAIN,
            context={"source": "user"},
            data={CONF_URL: "http://example.com", CONF_API_KEY: "api_key"},
        )
        if result.get("step_id") == "privacy":
            result = await hass.config_entries.flow.async_configure(
                result["flow_id"], _privacy_input(result)
            )
        assert result["type"] == data_entry_flow.FlowResultType.CREATE_ENTRY
        assert result["title"] == "http://example.com"
        assert result["data"][CONF_URL] == "http://example.com"
        assert result["data"][CONF_API_KEY] == "api_key"
        assert result["data"].get("webhook_id")
        assert result["data"].get("webhook_secret")


async def test_flow_user_cannot_connect(hass, mock_api):
    """Test the user step failure (cannot connect)."""
    with patch(
        "custom_components.aegisbot.config_flow.validate_input",
        side_effect=CannotConnect,
    ):
        result = await hass.config_entries.flow.async_init(
            DOMAIN,
            context={"source": "user"},
            data={CONF_URL: "http://example.com", CONF_API_KEY: "api_key"},
        )
        assert result["type"] == data_entry_flow.FlowResultType.FORM
        assert result["errors"] == {"base": "cannot_connect"}


async def test_flow_user_invalid_auth(hass, mock_api):
    """Test the user step failure (invalid auth)."""
    with patch(
        "custom_components.aegisbot.config_flow.validate_input",
        side_effect=InvalidAuth,
    ):
        result = await hass.config_entries.flow.async_init(
            DOMAIN,
            context={"source": "user"},
            data={CONF_URL: "http://example.com", CONF_API_KEY: "api_key"},
        )
        assert result["type"] == data_entry_flow.FlowResultType.FORM
        assert result["errors"] == {"base": "invalid_auth"}


async def test_flow_zeroconf_discovery(hass, mock_api):
    """Test zeroconf discovery step."""
    from homeassistant.helpers.service_info.zeroconf import ZeroconfServiceInfo

    discovery_info = ZeroconfServiceInfo(
        ip_address="192.168.1.100",
        ip_addresses=["192.168.1.100"],
        port=8077,
        hostname="aegisbot.local.",
        type="_ha-aegisbot._tcp.local.",
        name="AegisBot Home Assistant API._ha-aegisbot._tcp.local.",
        properties={
            "system_id": "test_sys_id",
            "api_key": "test_api_key",
            "version": "0.6.1",
        },
    )

    with patch(
        "custom_components.aegisbot.config_flow.validate_input",
        return_value={"title": "http://192.168.1.100:8077"},
    ):
        result = await hass.config_entries.flow.async_init(
            DOMAIN,
            context={"source": "zeroconf"},
            data=discovery_info,
        )
        assert result["type"] == data_entry_flow.FlowResultType.FORM
        assert result["step_id"] == "discovery_confirm"

        # Confirm step
        confirm_result = await hass.config_entries.flow.async_configure(
            result["flow_id"],
            user_input={},
        )
        if confirm_result.get("step_id") == "privacy":
            confirm_result = await hass.config_entries.flow.async_configure(
                confirm_result["flow_id"], _privacy_input(confirm_result)
            )
        assert confirm_result["type"] == data_entry_flow.FlowResultType.CREATE_ENTRY
        assert confirm_result["title"] == "http://192.168.1.100:8077"


async def test_options_flow(hass):
    """Test options flow for AegisBot."""
    from pytest_homeassistant_custom_component.common import MockConfigEntry

    from custom_components.aegisbot.const import (
        CONF_ALLOWED_CHAT_IDS,
        CONF_AUTO_SYNC_COMMANDS,
        CONF_DEFAULT_BOT_ID,
        CONF_ENABLE_TELEGRAM_PROXY,
        CONF_IGNORED_COMMANDS,
    )

    entry = MockConfigEntry(
        domain=DOMAIN,
        data={CONF_URL: "http://example.com", CONF_API_KEY: "api_key"},
        options={CONF_ALLOWED_CHAT_IDS: "-100123, -100456"},
    )
    entry.add_to_hass(hass)

    with patch("custom_components.aegisbot.async_setup_entry", return_value=True):
        result = await hass.config_entries.options.async_init(entry.entry_id)
        assert result["type"] == data_entry_flow.FlowResultType.FORM
        assert result["step_id"] == "init"

        result2 = await hass.config_entries.options.async_configure(
            result["flow_id"],
            user_input={
                "polling_proxy": {
                    "scan_interval": 60,
                    CONF_ENABLE_TELEGRAM_PROXY: True,
                    CONF_AUTO_SYNC_COMMANDS: True,
                },
                "commands_access": {
                    CONF_DEFAULT_BOT_ID: "MainBot",
                    CONF_IGNORED_COMMANDS: "secret_cmd, admin_only",
                    CONF_ALLOWED_CHAT_IDS: "-100789, -100999",
                },
                "github_api": {},
            },
        )
        await hass.async_block_till_done()
    assert result2["type"] == data_entry_flow.FlowResultType.CREATE_ENTRY
    assert result2["data"]["scan_interval"] == 60
    assert result2["data"][CONF_ENABLE_TELEGRAM_PROXY] is True
    assert result2["data"][CONF_AUTO_SYNC_COMMANDS] is True
    assert result2["data"][CONF_DEFAULT_BOT_ID] == "MainBot"
    assert result2["data"][CONF_IGNORED_COMMANDS] == "secret_cmd, admin_only"
    assert result2["data"][CONF_ALLOWED_CHAT_IDS] == "-100789, -100999"


async def test_flow_hassio_confirm_manual(hass):
    """Test hassio_confirm step with manual setup checked."""
    from unittest.mock import AsyncMock, MagicMock

    mock_client = MagicMock()
    mock_client.store.add_repository = AsyncMock()
    with (
        patch(
            "homeassistant.components.hassio.get_supervisor_client",
            return_value=mock_client,
        ),
        patch(
            "custom_components.aegisbot.config_flow.AegisBotConfigFlow._async_get_addon_manager",
            return_value=None,
        ),
    ):
        result = await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": "hassio"}
        )
        assert result["type"] == data_entry_flow.FlowResultType.FORM
        assert result["step_id"] == "hassio_confirm"

        confirm_result = await hass.config_entries.flow.async_configure(
            result["flow_id"],
            user_input={"manual_setup": True},
        )
        assert confirm_result["type"] == data_entry_flow.FlowResultType.FORM
        assert confirm_result["step_id"] == "user"


async def test_flow_hassio_confirm_install_fail(hass):
    """Test hassio_confirm step when installation fails."""
    from unittest.mock import AsyncMock, MagicMock

    mock_client = MagicMock()
    mock_client.store.add_repository = AsyncMock()

    class MockAddonManager:
        def __init__(self, *args, **kwargs):
            pass

        async def async_install_addon(self):
            raise Exception("App AegisBot does not exist in the store")

        async def async_start_addon(self):
            pass

    with (
        patch(
            "homeassistant.components.hassio.get_supervisor_client",
            return_value=mock_client,
        ),
        patch(
            "custom_components.aegisbot.config_flow.AegisBotConfigFlow._async_get_addon_manager",
            return_value=MockAddonManager(),
        ),
    ):
        result = await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": "hassio"}
        )
        assert result["type"] == data_entry_flow.FlowResultType.FORM
        assert result["step_id"] == "hassio_confirm"

        confirm_result = await hass.config_entries.flow.async_configure(
            result["flow_id"],
            user_input={"manual_setup": False},
        )
        assert confirm_result["type"] == data_entry_flow.FlowResultType.FORM
        assert confirm_result["step_id"] == "hassio_confirm"
        assert confirm_result["errors"] == {"base": "addon_install_error"}


async def test_flow_hassio_confirm_install_success(hass):
    """Test hassio_confirm step with successful installation."""
    from unittest.mock import AsyncMock, MagicMock

    mock_client = MagicMock()
    mock_client.store.add_repository = AsyncMock()

    class MockAddonManager:
        def __init__(self, *args, **kwargs):
            pass

        async def async_install_addon(self):
            pass

        async def async_start_addon(self):
            pass

    with (
        patch(
            "homeassistant.components.hassio.get_supervisor_client",
            return_value=mock_client,
        ),
        patch(
            "custom_components.aegisbot.config_flow.AegisBotConfigFlow._async_get_addon_manager",
            return_value=MockAddonManager(),
        ),
        patch(
            "custom_components.aegisbot.config_flow.AegisBotConfigFlow._async_prefill_addon_info"
        ) as mock_prefill,
    ):
        result = await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": "hassio"}
        )
        assert result["type"] == data_entry_flow.FlowResultType.FORM
        assert result["step_id"] == "hassio_confirm"

        confirm_result = await hass.config_entries.flow.async_configure(
            result["flow_id"],
            user_input={"manual_setup": False},
        )
        assert confirm_result["type"] == data_entry_flow.FlowResultType.FORM
        assert confirm_result["step_id"] == "user"
        mock_prefill.assert_called_once_with("edfe50eb_aegisbot")


async def test_flow_hassio_discovery_already_configured_different_repo_hash(hass):
    """Test hassio discovery aborts when addon is already configured under another repo hash."""
    from types import SimpleNamespace

    from pytest_homeassistant_custom_component.common import MockConfigEntry

    entry = MockConfigEntry(
        domain=DOMAIN,
        unique_id="edfe50eb_aegisbot",
        data={CONF_URL: "http://example.com:8077", CONF_API_KEY: "test"},
    )
    entry.add_to_hass(hass)

    result = await hass.config_entries.flow.async_init(
        DOMAIN,
        context={"source": "hassio"},
        data=SimpleNamespace(slug="605cee21_aegisbot"),
    )
    assert result["type"] == data_entry_flow.FlowResultType.ABORT
    assert result["reason"] == "already_configured"
    assert entry.unique_id == "605cee21_aegisbot"
