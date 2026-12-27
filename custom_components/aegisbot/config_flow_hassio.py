"""Supervisor / Add-on discovery mixin for AegisBot config flow."""

from __future__ import annotations

import os
from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigFlowResult
from homeassistant.const import CONF_URL

try:
    from homeassistant.helpers.service_info.hassio import HassioServiceInfo
except ImportError:
    from homeassistant.components.hassio import (  # type: ignore[attr-defined,no-redef]
        HassioServiceInfo,
    )

from .const import CONF_API_KEY, LOGGER

DEFAULT_PORT = 8077
ADDON_STABLE_SLUG = "edfe50eb_aegisbot"
ADDON_EDGE_SLUG = "edfe50eb_aegisbot_edge"
ADDON_NAME = "AegisBot"


class HassioFlowMixin:
    """Mixin implementing Supervisor add-on discovery and installation steps."""

    hass: Any
    discovery_info: dict[str, Any]
    _addon_slug: str | None
    _url: str | None

    async def _async_get_addon_manager(self, slug: str) -> Any:
        """Return the addon manager."""
        try:
            from homeassistant.components.hassio import (
                AddonManager,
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
            await self._async_try_read_local_token()
            LOGGER.debug("Pre-filled AegisBot addon info: %s", self.discovery_info)
        except Exception as err:  # noqa: BLE001
            LOGGER.warning("Could not pre-fill addon info: %s", err)

    async def _async_try_read_local_token(self) -> None:
        """Read local API token off the event loop when supported."""
        if self.discovery_info.get(CONF_API_KEY):
            return
        hass = getattr(self, "hass", None)
        if hass is not None and hasattr(hass, "async_add_executor_job"):
            await hass.async_add_executor_job(self._try_read_local_token)
        else:
            self._try_read_local_token()

    def _try_read_local_token(self) -> None:
        """Attempt to read API token from persistent storage file."""
        if not self.discovery_info.get(CONF_API_KEY):
            try:
                data_dir = "/data" if os.name != "nt" else os.path.abspath("data")
                token_file = os.path.join(data_dir, ".api_token")
                if os.path.exists(token_file):
                    with open(token_file, encoding="utf-8") as token_handle:
                        tok = token_handle.read().strip()
                        if tok:
                            self.discovery_info[CONF_API_KEY] = tok
            except OSError as err:
                LOGGER.debug("Could not read local API token file: %s", err)

    async def async_step_hassio(
        self, discovery_info: HassioServiceInfo | None = None
    ) -> ConfigFlowResult:
        """Handle supervisor discovery or addon check."""
        flow: Any = self
        if discovery_info is not None:
            slug = getattr(discovery_info, "slug", None)
            if slug:
                for supported in (
                    "aegisbot",
                    "aegisbot-edge",
                    "aegisbot_edge",
                    ADDON_STABLE_SLUG,
                    ADDON_EDGE_SLUG,
                ):
                    if slug == supported or slug.endswith(f"_{supported}"):
                        slug_suffix = (
                            "aegisbot_edge"
                            if slug.endswith(("aegisbot_edge", "aegisbot-edge"))
                            else "aegisbot"
                        )
                        for entry in flow._async_current_entries():
                            entry_url = entry.data.get(CONF_URL, "")
                            entry_uid = entry.unique_id or ""
                            same_addon_uid = entry_uid.endswith(
                                (f"_{slug_suffix}", f"_{slug_suffix.replace('_', '-')}")
                            ) or entry_uid in (
                                slug,
                                f"{slug}_{DEFAULT_PORT}",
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
                                    flow.hass.config_entries.async_update_entry(
                                        entry, unique_id=slug
                                    )
                                return flow.async_abort(reason="already_configured")
                        await flow.async_set_unique_id(slug)
                        flow._abort_if_unique_id_configured()
                        await self._async_prefill_addon_info(slug)
                        return await flow.async_step_user()
            return flow.async_abort(reason="not_supported")

        try:
            from homeassistant.components.hassio import (
                AddonState,
            )
        except (ImportError, AttributeError):
            return await flow.async_step_user()

        for slug in (ADDON_STABLE_SLUG, ADDON_EDGE_SLUG, "local_aegisbot", "aegisbot"):
            addon_manager = await self._async_get_addon_manager(slug)
            if addon_manager is None:
                continue
            try:
                addon_info = await addon_manager.async_get_addon_info()
                if addon_info.state != AddonState.NOT_INSTALLED:
                    await self._async_prefill_addon_info(slug)
                    return await flow.async_step_user()
            except Exception as err:  # noqa: BLE001
                LOGGER.debug("Addon lookup failed for %s: %s", slug, err)
                continue

        return await self.async_step_hassio_confirm()

    async def async_step_hassio_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Confirm installation of the official addon."""
        flow: Any = self
        errors: dict[str, str] = {}
        if user_input is not None:
            if user_input.get("manual_setup"):
                return await flow.async_step_user()

            try:
                from homeassistant.components.hassio import get_supervisor_client

                client = get_supervisor_client(flow.hass)
                try:
                    from aiohasupervisor.models.addons import StoreAddRepository

                    repo_payload: Any = StoreAddRepository(
                        repository="https://faserf.github.io/hassio-addons/store/aegisbot/"
                    )
                except ImportError:
                    repo_payload = "https://faserf.github.io/hassio-addons/store/aegisbot/"

                try:
                    await client.store.add_repository(repo_payload)
                except Exception as repo_err:  # noqa: BLE001
                    LOGGER.debug(
                        "Could not add addon repository %s: %s",
                        "https://faserf.github.io/hassio-addons/store/aegisbot/",
                        repo_err,
                    )
            except Exception as sup_err:  # noqa: BLE001
                LOGGER.debug("Supervisor client unavailable: %s", sup_err)

            slug = ADDON_STABLE_SLUG
            addon_manager = await self._async_get_addon_manager(slug)
            try:
                if addon_manager:
                    await addon_manager.async_install_addon()
                    await addon_manager.async_start_addon()
            except Exception as err:  # noqa: BLE001
                LOGGER.error("Failed to install AegisBot addon (%s): %s", slug, err)
                errors["base"] = "addon_install_error"
                return flow.async_show_form(
                    step_id="hassio_confirm",
                    data_schema=vol.Schema(
                        {vol.Optional("manual_setup", default=False): bool}
                    ),
                    errors=errors,
                    description_placeholders={"addon": ADDON_NAME},
                )
            await self._async_prefill_addon_info(slug)
            return await flow.async_step_user()

        return flow.async_show_form(
            step_id="hassio_confirm",
            data_schema=vol.Schema({vol.Optional("manual_setup", default=False): bool}),
            description_placeholders={"addon": ADDON_NAME},
        )
