"""Config flow for AegisBot integration."""

from __future__ import annotations

import asyncio
import os
from typing import Any

import voluptuous as vol
from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.const import CONF_URL
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.aiohttp_client import async_get_clientsession

try:
    from homeassistant.helpers.service_info.hassio import HassioServiceInfo
except ImportError:
    from homeassistant.components.hassio import (  # type: ignore[no-redef,assignment,attr-defined]
        HassioServiceInfo,
    )

try:
    from homeassistant.helpers.service_info.zeroconf import ZeroconfServiceInfo
except ImportError:
    try:
        from homeassistant.components.zeroconf import (  # type: ignore[no-redef,assignment,attr-defined]
            ZeroconfServiceInfo,
        )
    except (ImportError, ModuleNotFoundError):
        from unittest.mock import MagicMock

        ZeroconfServiceInfo = MagicMock()  # type: ignore[misc,assignment]

try:
    from homeassistant.helpers import selector
except ImportError:
    from unittest.mock import MagicMock

    selector = MagicMock()  # type: ignore[assignment]

from .api import (
    AegisBotApiClient,
    AegisBotApiClientAuthenticationError,
    AegisBotApiClientCommunicationError,
    AegisBotApiClientError,
)
from .config_flow_base import (
    BaseConfigFlow,
    BaseOptionsFlow,
    build_boolean_selector,
    build_number_selector,
    build_password_selector,
    build_text_selector,
    build_url_selector,
)
from .const import (
    CONF_ALLOWED_CHAT_IDS,
    CONF_API_KEY,
    CONF_AUTO_SYNC_COMMANDS,
    CONF_DEFAULT_BOT_ID,
    CONF_ENABLE_TELEGRAM_PROXY,
    CONF_IGNORED_COMMANDS,
    DOMAIN,
    LOGGER,
)

DEFAULT_PORT = 8077
ADDON_STABLE_SLUG = "edfe50eb_aegisbot"
ADDON_EDGE_SLUG = "edfe50eb_aegisbot_edge"
ADDON_NAME = "AegisBot"

STEP_USER_DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_URL): build_url_selector(),
        vol.Required(CONF_API_KEY): build_password_selector(),
        vol.Optional(CONF_ALLOWED_CHAT_IDS): build_text_selector(),
    }
)


async def validate_input(hass: HomeAssistant, data: dict[str, Any]) -> dict[str, Any]:
    """Validate the user input allows us to connect.

    Data has the keys from STEP_USER_DATA_SCHEMA with values provided by the user.
    """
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
    except AegisBotApiClientError as exception:
        raise exception

    # Return info that you want to store in the config entry.
    return {"title": data[CONF_URL]}


class AegisBotConfigFlow(BaseConfigFlow, domain=DOMAIN):  # type: ignore
    """Handle a config flow for AegisBot."""

    VERSION = 1

    def __init__(self) -> None:
        """Initialize the flow."""
        self.discovery_info: dict[str, Any] = {}
        self._addon_slug: str | None = None
        self._url: str | None = None

    async def _async_get_addon_manager(self, slug: str) -> Any:
        """Return the addon manager."""
        try:
            from homeassistant.components.hassio import (
                AddonManager,  # type: ignore[attr-defined]
            )

            return AddonManager(self.hass, LOGGER, ADDON_NAME, slug)
        except (ImportError, AttributeError):
            return None

    async def _async_prefill_addon_info(self, slug: str) -> None:
        """Pre-fill addon info from Supervisor."""
        addon_manager = await self._async_get_addon_manager(slug)
        try:
            if addon_manager is None:
                return
            addon_info = await addon_manager.async_get_addon_info()
            host = slug.replace("_", "-")
            port = DEFAULT_PORT

            network = getattr(addon_info, "network", None) or (
                addon_info.get("network") if isinstance(addon_info, dict) else None
            )
            if network:
                for internal, external in network.items():
                    if internal.startswith(f"{DEFAULT_PORT}/"):
                        port = external
                        break

            self.discovery_info[CONF_URL] = f"http://{host}:{port}"
            self._url = self.discovery_info[CONF_URL]
            self._addon_slug = slug

            # Check if token exists in /data/.api_token
            self._try_read_local_token()

            LOGGER.debug("Pre-filled AegisBot addon info: %s", self.discovery_info)
        except Exception as e:  # noqa: BLE001
            LOGGER.warning("Could not pre-fill addon info: %s", e)

    def _try_read_local_token(self) -> None:
        """Attempt to read API token from persistent storage file."""
        if not self.discovery_info.get(CONF_API_KEY):
            try:
                data_dir = "/data" if os.name != "nt" else os.path.abspath("data")
                token_file = os.path.join(data_dir, ".api_token")
                if os.path.exists(token_file):
                    with open(token_file, encoding="utf-8") as f:
                        tok = f.read().strip()
                        if tok:
                            self.discovery_info[CONF_API_KEY] = tok
            except Exception:  # noqa: BLE001
                pass

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the initial step."""
        errors: dict[str, str] = {}

        suggested_url = (
            self.discovery_info.get(CONF_URL) or f"http://localhost:{DEFAULT_PORT}"
        )

        if user_input is None and not self.discovery_info.get(CONF_URL):
            candidates = [
                "localhost",
                "edfe50eb-aegisbot",
                "edfe50eb-aegisbot-edge",
                "local-aegisbot",
                "aegisbot",
            ]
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
                except Exception:
                    continue

        self._try_read_local_token()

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
                return await self.async_finish_with_privacy(
                    title=info["title"], data=user_input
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
        self._try_read_local_token()
        api_key = self.discovery_info.get(CONF_API_KEY, "")

        if user_input is not None:
            final_api_key = user_input.get(CONF_API_KEY) or api_key
            return await self.async_step_user(
                {
                    CONF_URL: url,
                    CONF_API_KEY: final_api_key,
                }
            )

        if api_key:
            # Token is known: simple 1-click confirmation dialog
            return self.async_show_form(
                step_id="discovery_confirm",
                description_placeholders={"url": url},
            )

        # Token is unknown: show input field for API Key
        return self.async_show_form(
            step_id="discovery_confirm",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_API_KEY, default=""): str,
                }
            ),
            description_placeholders={"url": url},
        )

    async def async_step_hassio(
        self, discovery_info: HassioServiceInfo | None = None
    ) -> ConfigFlowResult:
        """Handle supervisor discovery or addon check."""
        if discovery_info is not None:
            slug = getattr(discovery_info, "slug", None)
            if slug:
                for supported in [
                    "aegisbot",
                    "aegisbot-edge",
                    "aegisbot_edge",
                    ADDON_STABLE_SLUG,
                    ADDON_EDGE_SLUG,
                ]:
                    if slug == supported or slug.endswith(f"_{supported}"):
                        slug_suffix = (
                            "aegisbot_edge"
                            if slug.endswith(("aegisbot_edge", "aegisbot-edge"))
                            else "aegisbot"
                        )
                        for entry in self._async_current_entries():
                            entry_url = entry.data.get(CONF_URL, "")
                            entry_uid = entry.unique_id or ""
                            same_addon_uid = entry_uid.endswith(
                                (f"_{slug_suffix}", f"_{slug_suffix.replace('_', '-')}")
                            ) or entry_uid in (
                                slug,
                                f"{slug}_8077",
                                slug_suffix,
                            )
                            has_hassio_discovery = bool(
                                getattr(entry, "discovery_keys", {}).get("hassio")
                            )
                            if (
                                same_addon_uid
                                or has_hassio_discovery
                                or "127.0.0.1" in entry_url
                                or "localhost" in entry_url
                                or slug in entry_url
                                or slug.replace("_", "-") in entry_url
                            ):
                                if entry.unique_id != slug:
                                    self.hass.config_entries.async_update_entry(
                                        entry, unique_id=slug
                                    )
                                return self.async_abort(reason="already_configured")
                        await self.async_set_unique_id(slug)
                        self._abort_if_unique_id_configured()
                        await self._async_prefill_addon_info(slug)
                        return await self.async_step_user()
            return self.async_abort(reason="not_supported")

        try:
            from homeassistant.components.hassio import (
                AddonState,  # type: ignore[attr-defined]
            )
        except (ImportError, AttributeError):
            return await self.async_step_user()

        for slug in [ADDON_STABLE_SLUG, ADDON_EDGE_SLUG, "local_aegisbot", "aegisbot"]:
            addon_manager = await self._async_get_addon_manager(slug)
            if addon_manager is None:
                continue
            try:
                addon_info = await addon_manager.async_get_addon_info()
                if addon_info.state != AddonState.NOT_INSTALLED:
                    await self._async_prefill_addon_info(slug)
                    return await self.async_step_user()
            except Exception:  # noqa: BLE001
                continue

        return await self.async_step_hassio_confirm()

    async def async_step_hassio_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Confirm installation of the official addon."""
        errors: dict[str, str] = {}
        if user_input is not None:
            if user_input.get("manual_setup"):
                return await self.async_step_user()

            # Ensure repository is available in Supervisor store
            try:
                from homeassistant.components.hassio import get_supervisor_client

                client = get_supervisor_client(self.hass)
                try:
                    from aiohasupervisor.models.addons import StoreAddRepository

                    repo_payload: Any = StoreAddRepository(
                        repository="https://github.com/FaserF/hassio-addons"
                    )
                except ImportError:
                    repo_payload = "https://github.com/FaserF/hassio-addons"

                try:
                    await client.store.add_repository(repo_payload)
                except Exception as repo_err:  # noqa: BLE001
                    LOGGER.debug(
                        "Could not add addon repository %s: %s",
                        "https://github.com/FaserF/hassio-addons",
                        repo_err,
                    )
            except Exception:  # noqa: BLE001
                pass

            slug = ADDON_STABLE_SLUG
            addon_manager = await self._async_get_addon_manager(slug)
            try:
                if addon_manager:
                    await addon_manager.async_install_addon()
                    await addon_manager.async_start_addon()
            except Exception as e:  # noqa: BLE001
                LOGGER.error("Failed to install AegisBot addon (%s): %s", slug, e)
                errors["base"] = "addon_install_error"
                return self.async_show_form(
                    step_id="hassio_confirm",
                    data_schema=vol.Schema(
                        {vol.Optional("manual_setup", default=False): bool}
                    ),
                    errors=errors,
                    description_placeholders={"addon": ADDON_NAME},
                )
            await self._async_prefill_addon_info(slug)
            return await self.async_step_user()

        return self.async_show_form(
            step_id="hassio_confirm",
            data_schema=vol.Schema({vol.Optional("manual_setup", default=False): bool}),
            description_placeholders={"addon": ADDON_NAME},
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: ConfigEntry,
    ) -> OptionsFlow:
        """Create the options flow."""
        return AegisBotOptionsFlowHandler()


class AegisBotOptionsFlowHandler(BaseOptionsFlow):
    """Handle options for AegisBot."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Manage the options."""
        _sec = {"polling_proxy", "commands_access"}
        if user_input is not None:
            flat = self.flatten_section_input(user_input, section_keys=_sec)
            coordinator = self.hass.data.get(DOMAIN, {}).get(self._entry.entry_id)
            if coordinator and CONF_ALLOWED_CHAT_IDS in flat:
                raw_chats = flat[CONF_ALLOWED_CHAT_IDS]
                chat_list = (
                    [x.strip() for x in raw_chats.split(",") if x.strip()]
                    if isinstance(raw_chats, str)
                    else raw_chats
                )
                self.hass.async_create_task(
                    coordinator.api.async_telegram_set_allowed_chats(chat_list)
                )
            return self.async_save_options(flat)

        current_allowed = self.config_entry.options.get(
            CONF_ALLOWED_CHAT_IDS, self.config_entry.data.get(CONF_ALLOWED_CHAT_IDS, "")
        )
        if isinstance(current_allowed, list):
            current_allowed = ", ".join(str(x) for x in current_allowed)

        current_proxy = self.config_entry.options.get(
            CONF_ENABLE_TELEGRAM_PROXY,
            self.config_entry.data.get(CONF_ENABLE_TELEGRAM_PROXY, True),
        )
        current_sync = self.config_entry.options.get(
            CONF_AUTO_SYNC_COMMANDS,
            self.config_entry.data.get(CONF_AUTO_SYNC_COMMANDS, True),
        )
        current_default_bot = self.config_entry.options.get(
            CONF_DEFAULT_BOT_ID,
            self.config_entry.data.get(CONF_DEFAULT_BOT_ID, ""),
        )
        current_ignored_cmds = self.config_entry.options.get(
            CONF_IGNORED_COMMANDS,
            self.config_entry.data.get(CONF_IGNORED_COMMANDS, ""),
        )

        sections = {
            "polling_proxy": (
                {
                    vol.Optional(
                        "scan_interval",
                        default=int(self.get_option("scan_interval", 30)),
                    ): build_number_selector(5, 300, step=5, unit="s"),
                    vol.Optional(
                        CONF_ENABLE_TELEGRAM_PROXY, default=bool(current_proxy)
                    ): build_boolean_selector(),
                    vol.Optional(
                        CONF_AUTO_SYNC_COMMANDS, default=bool(current_sync)
                    ): build_boolean_selector(),
                },
                False,
            ),
            "commands_access": (
                {
                    vol.Optional(
                        CONF_DEFAULT_BOT_ID, default=current_default_bot
                    ): build_text_selector(),
                    vol.Optional(
                        CONF_IGNORED_COMMANDS, default=current_ignored_cmds
                    ): build_text_selector(),
                    vol.Optional(
                        CONF_ALLOWED_CHAT_IDS, default=current_allowed
                    ): build_text_selector(),
                },
                True,
            ),
        }
        return self.async_show_form(
            step_id="init",
            data_schema=self.build_section_schema(sections),
        )


class CannotConnect(HomeAssistantError):
    """Error to indicate we cannot connect."""


class InvalidAuth(HomeAssistantError):
    """Error to indicate there is invalid auth."""
