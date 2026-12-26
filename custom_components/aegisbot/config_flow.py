"""Config flow for AegisBot integration."""

from __future__ import annotations

import asyncio
import secrets
from typing import Any

import voluptuous as vol
from homeassistant.components import webhook
from homeassistant.config_entries import ConfigEntry, ConfigFlowResult, OptionsFlow
from homeassistant.const import CONF_URL
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.aiohttp_client import async_get_clientsession

try:
    from homeassistant.helpers.service_info.zeroconf import ZeroconfServiceInfo
except ImportError:
    try:
        from homeassistant.components.zeroconf import (  # type: ignore[attr-defined,no-redef]
            ZeroconfServiceInfo,
        )
    except (ImportError, ModuleNotFoundError):
        from unittest.mock import MagicMock

        ZeroconfServiceInfo = MagicMock()

from .api import (
    AegisBotApiClient,
    AegisBotApiClientAuthenticationError,
    AegisBotApiClientCommunicationError,
    AegisBotApiClientError,
)
from .config_flow_base import (
    BaseConfigFlow,
    build_password_selector,
    build_text_selector,
    build_url_selector,
)
from .config_flow_hassio import DEFAULT_PORT, HassioFlowMixin
from .config_flow_options import AegisBotOptionsFlowHandler
from .const import (
    CONF_ALLOWED_CHAT_IDS,
    CONF_API_KEY,
    CONF_WEBHOOK_ID,
    CONF_WEBHOOK_SECRET,
    DOMAIN,
    LOGGER,
)

STEP_USER_DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_URL): build_url_selector(),
        vol.Required(CONF_API_KEY): build_password_selector(),
        vol.Optional(CONF_ALLOWED_CHAT_IDS): build_text_selector(),
    }
)


async def validate_input(hass: HomeAssistant, data: dict[str, Any]) -> dict[str, Any]:
    """Validate the user input allows us to connect."""
    session = async_get_clientsession(hass)
    client = AegisBotApiClient(
        url=data[CONF_URL],
        api_key=data[CONF_API_KEY],
        session=session,
    )

    try:
        await client.async_get_data()
    except AegisBotApiClientAuthenticationError as exception:
        raise InvalidAuth from exception
    except AegisBotApiClientCommunicationError as exception:
        raise CannotConnect from exception
    except AegisBotApiClientError:
        raise

    return {"title": "AegisBot"}


class AegisBotConfigFlow(HassioFlowMixin, BaseConfigFlow, domain=DOMAIN):
    """Handle a config flow for AegisBot."""

    VERSION = 1

    def __init__(self) -> None:
        """Initialize the flow."""
        self.discovery_info: dict[str, Any] = {}
        self._addon_slug: str | None = None
        self._url: str | None = None
        self._reauth_entry: ConfigEntry | None = None

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the initial step."""
        errors: dict[str, str] = {}
        suggested_url = (
            self.discovery_info.get(CONF_URL) or f"http://localhost:{DEFAULT_PORT}"
        )

        if user_input is None and not self.discovery_info.get(CONF_URL):
            candidates = (
                "localhost",
                "edfe50eb-aegisbot",
                "edfe50eb-aegisbot-edge",
                "local-aegisbot",
                "aegisbot",
            )
            for candidate in candidates:
                try:
                    _, writer = await asyncio.wait_for(
                        asyncio.open_connection(candidate, DEFAULT_PORT),
                        timeout=0.3,
                    )
                    writer.close()
                    await writer.wait_closed()
                    suggested_url = f"http://{candidate}:{DEFAULT_PORT}"
                    break
                except TimeoutError:
                    continue
                except Exception as err:  # noqa: BLE001
                    LOGGER.debug("Candidate %s unreachable: %s", candidate, err)
                    continue

        await self._async_try_read_local_token()

        if user_input is not None:
            try:
                info = await validate_input(self.hass, user_input)
            except CannotConnect:
                errors["base"] = "cannot_connect"
            except InvalidAuth:
                errors["base"] = "invalid_auth"
            except Exception:  # pylint: disable=broad-except
                LOGGER.exception("Unexpected exception")
                errors["base"] = "unknown"
            else:
                url = user_input[CONF_URL].rstrip("/")
                if not self.unique_id:
                    await self.async_set_unique_id(url)
                self._abort_if_unique_id_configured(updates=user_input)
                entry_data = {
                    **user_input,
                    CONF_WEBHOOK_ID: webhook.async_generate_id(),
                    CONF_WEBHOOK_SECRET: secrets.token_urlsafe(32),
                }
                return await self.async_finish_with_privacy(
                    title=info["title"], data=entry_data
                )

        prefilled_key = self.discovery_info.get(CONF_API_KEY, "")
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_URL,
                        default=user_input.get(CONF_URL)
                        if user_input
                        else suggested_url,
                    ): str,
                    vol.Required(
                        CONF_API_KEY,
                        default=user_input.get(CONF_API_KEY)
                        if user_input
                        else prefilled_key,
                    ): str,
                }
            ),
            errors=errors,
        )

    async def async_step_reauth(self, entry_data: dict[str, Any]) -> ConfigFlowResult:
        """Handle reauthentication when credentials become invalid."""
        self._reauth_entry = self.hass.config_entries.async_get_entry(
            self.context["entry_id"]
        )
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Confirm updated API key for reauthentication."""
        errors: dict[str, str] = {}
        entry = self._reauth_entry or self.hass.config_entries.async_get_entry(
            self.context["entry_id"]
        )
        if entry is None:
            return self.async_abort(reason="unknown")

        if user_input is not None:
            updated = {
                **entry.data,
                CONF_API_KEY: user_input[CONF_API_KEY],
            }
            try:
                await validate_input(self.hass, updated)
            except CannotConnect:
                errors["base"] = "cannot_connect"
            except InvalidAuth:
                errors["base"] = "invalid_auth"
            except Exception:  # pylint: disable=broad-except
                LOGGER.exception("Unexpected exception during reauth")
                errors["base"] = "unknown"
            else:
                return self.async_update_reload_and_abort(
                    entry,
                    data=updated,
                    reason="reauth_successful",
                )

        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=vol.Schema({vol.Required(CONF_API_KEY): str}),
            errors=errors,
            description_placeholders={"url": entry.data.get(CONF_URL, "")},
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle reconfiguration of URL and API key."""
        errors: dict[str, str] = {}
        entry = self.hass.config_entries.async_get_entry(self.context["entry_id"])
        if entry is None:
            return self.async_abort(reason="unknown")

        if user_input is not None:
            updated = {
                **entry.data,
                CONF_URL: user_input[CONF_URL].rstrip("/"),
                CONF_API_KEY: user_input[CONF_API_KEY],
            }
            try:
                await validate_input(self.hass, updated)
            except CannotConnect:
                errors["base"] = "cannot_connect"
            except InvalidAuth:
                errors["base"] = "invalid_auth"
            except Exception:  # pylint: disable=broad-except
                LOGGER.exception("Unexpected exception during reconfigure")
                errors["base"] = "unknown"
            else:
                return self.async_update_reload_and_abort(
                    entry,
                    data=updated,
                    reason="reconfigure_successful",
                )

        return self.async_show_form(
            step_id="reconfigure",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_URL,
                        default=user_input.get(CONF_URL)
                        if user_input
                        else entry.data.get(CONF_URL, ""),
                    ): str,
                    vol.Required(
                        CONF_API_KEY,
                        default=user_input.get(CONF_API_KEY)
                        if user_input
                        else entry.data.get(CONF_API_KEY, ""),
                    ): str,
                }
            ),
            errors=errors,
        )

    async def async_step_zeroconf(
        self, discovery_info: ZeroconfServiceInfo
    ) -> ConfigFlowResult:
        """Handle zeroconf discovery."""
        host = discovery_info.host
        port = discovery_info.port
        properties = discovery_info.properties

        def decode_property(key: str) -> str | None:
            value = properties.get(key)
            if isinstance(value, bytes):
                return value.decode("utf-8")
            return str(value) if value is not None else None

        system_id = decode_property("system_id")
        api_key = decode_property("api_key")

        suggested_url = f"http://{host}:{port}"
        self.discovery_info[CONF_URL] = suggested_url
        self.discovery_info["system_id"] = system_id
        if api_key:
            self.discovery_info[CONF_API_KEY] = api_key

        unique_id = system_id or f"{host}:{port}"
        await self.async_set_unique_id(unique_id)
        self._abort_if_unique_id_configured(updates={CONF_URL: suggested_url})

        self.context.update(
            {
                "title_placeholders": {"url": suggested_url},
                "hassio_checked": True,
            }  # type: ignore[typeddict-item]
        )
        return await self.async_step_discovery_confirm()

    async def async_step_discovery_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Confirm discovery."""
        url = self.discovery_info.get(CONF_URL, "")
        await self._async_try_read_local_token()
        api_key = self.discovery_info.get(CONF_API_KEY, "")

        if user_input is not None:
            final_api_key = user_input.get(CONF_API_KEY) or api_key
            return await self.async_step_user(
                {CONF_URL: url, CONF_API_KEY: final_api_key}
            )

        if api_key:
            return self.async_show_form(
                step_id="discovery_confirm",
                description_placeholders={"url": url},
            )

        return self.async_show_form(
            step_id="discovery_confirm",
            data_schema=vol.Schema({vol.Required(CONF_API_KEY, default=""): str}),
            description_placeholders={"url": url},
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """Create the options flow."""
        return AegisBotOptionsFlowHandler()


class CannotConnect(HomeAssistantError):
    """Error to indicate we cannot connect."""


class InvalidAuth(HomeAssistantError):
    """Error to indicate there is invalid auth."""
