"""DataUpdateCoordinator for AegisBot."""

from __future__ import annotations

import asyncio
from datetime import timedelta
from typing import Any

import aiohttp
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

try:
    from homeassistant.helpers.update_coordinator import (  # type: ignore[attr-defined]
        UpdateFailedUnreachable,
    )
except ImportError:
    UpdateFailedUnreachable = UpdateFailed

from .api import (
    AegisBotApiClient,
    AegisBotApiClientAuthenticationError,
    AegisBotApiClientCommunicationError,
    AegisBotApiClientError,
)
from .const import (
    CONF_API_KEY,
    CONF_SCAN_INTERVAL,
    CONF_URL,
    DEFAULT_UPDATE_INTERVAL,
    DOMAIN,
    LOGGER,
)


def get_system_device_id(hass: HomeAssistant, entry: ConfigEntry) -> str:
    """Return the device registry ID of the parent AegisBot hub device."""
    dev_reg = dr.async_get(hass)
    device = dev_reg.async_get_or_create(
        config_entry_id=entry.entry_id,
        identifiers={(DOMAIN, entry.entry_id)},
        name="AegisBot System",
        manufacturer="AegisBot",
        entry_type=dr.DeviceEntryType.SERVICE,
    )
    return device.id


def build_group_device_info(
    entry: ConfigEntry,
    group_id: int,
    group_title: str,
    parent_device_id: str | None = None,
) -> dr.ChildDeviceInfo | dr.DeviceInfo:
    """Build ChildDeviceInfo (or DeviceInfo fallback) for a group device."""
    identifiers = {(DOMAIN, f"{entry.entry_id}_group_{group_id}")}
    name = f"Group: {group_title}"
    if parent_device_id is not None and hasattr(dr, "ChildDeviceInfo"):
        return dr.ChildDeviceInfo(
            identifiers=identifiers,
            name=name,
            parent_device_id=parent_device_id,
        )
    return dr.DeviceInfo(
        identifiers=identifiers,
        name=name,
    )


class AegisBotDataCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Class to manage fetching AegisBot data."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        """Initialize."""
        raw_interval = entry.options.get(
            CONF_SCAN_INTERVAL,
            entry.data.get(CONF_SCAN_INTERVAL, DEFAULT_UPDATE_INTERVAL),
        )
        try:
            interval_seconds = max(5, int(raw_interval))
        except (TypeError, ValueError):
            interval_seconds = DEFAULT_UPDATE_INTERVAL

        super().__init__(
            hass,
            LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=timedelta(seconds=interval_seconds),
        )
        self.entry = entry
        self.api = AegisBotApiClient(
            url=entry.data[CONF_URL],
            api_key=entry.data[CONF_API_KEY],
            session=async_get_clientsession(hass),
        )

    async def _async_update_data(self) -> dict[str, Any]:
        """Update data via library with bounded concurrency and graceful fallback."""
        sem = asyncio.Semaphore(4)

        async def _guarded(coro: Any) -> Any:
            async with sem:
                return await coro

        prev: dict[str, Any] = self.data if isinstance(self.data, dict) else {}

        try:
            results = (
                health,
                stats,
                groups,
                locks,
                intel,
                maintenance,
                whatsapp,
                hermes_cfg,
                hermes_analytics,
            ) = await asyncio.gather(
                _guarded(self.api.async_get_data()),
                _guarded(self.api.async_get_stats()),
                _guarded(self.api.async_get_group_health()),
                _guarded(self.api.async_get_all_locks()),
                _guarded(self.api.async_get_security_intel()),
                _guarded(self.api.async_get_maintenance_status()),
                _guarded(self.api.async_get_whatsapp_status()),
                _guarded(self.api.async_get_hermes_connector_config()),
                _guarded(self.api.async_get_hermes_connector_analytics()),
                return_exceptions=True,
            )

            for result in results:
                if isinstance(result, AegisBotApiClientAuthenticationError):
                    raise ConfigEntryAuthFailed(
                        f"Authentication failed: {result}"
                    ) from result
            if isinstance(health, BaseException):
                if isinstance(
                    health,
                    (
                        AegisBotApiClientCommunicationError,
                        TimeoutError,
                        aiohttp.ClientError,
                    ),
                ):
                    raise UpdateFailedUnreachable(
                        f"Error communicating with API: {health}"
                    ) from health
                raise UpdateFailed(f"Error communicating with API: {health}") from health

            lock_map: dict[Any, Any] = prev.get("locks", {})
            if isinstance(locks, list):
                lock_map = {
                    lock_data["group_id"]: lock_data["locks"]
                    for lock_data in locks
                    if isinstance(lock_data, dict)
                    and "group_id" in lock_data
                    and "locks" in lock_data
                }

            groups_map: dict[Any, Any] = prev.get("groups", {})
            if isinstance(groups, list):
                groups_map = {
                    (
                        int(g["group_id"])
                        if str(g.get("group_id", "")).lstrip("-").isdigit()
                        else g.get("group_id")
                    ): g
                    for g in groups
                    if isinstance(g, dict) and "group_id" in g
                }

            return {
                "health": health
                if isinstance(health, dict)
                else prev.get("health", {}),
                "stats": (
                    stats.get("data", {})
                    if isinstance(stats, dict)
                    else prev.get("stats", {})
                ),
                "groups": groups_map,
                "locks": lock_map,
                "intel": (
                    intel.get("data", {})
                    if isinstance(intel, dict)
                    else prev.get("intel", {})
                ),
                "maintenance": (
                    maintenance.get("data", {})
                    if isinstance(maintenance, dict) and "data" in maintenance
                    else (
                        maintenance
                        if isinstance(maintenance, dict)
                        else prev.get("maintenance", {})
                    )
                ),
                "whatsapp": (
                    whatsapp.get("data", {})
                    if isinstance(whatsapp, dict) and "data" in whatsapp
                    else (
                        whatsapp
                        if isinstance(whatsapp, dict)
                        else prev.get("whatsapp", {})
                    )
                ),
                "hermes_connector": (
                    hermes_cfg
                    if isinstance(hermes_cfg, dict)
                    else prev.get("hermes_connector", {})
                ),
                "hermes_analytics": (
                    hermes_analytics
                    if isinstance(hermes_analytics, dict)
                    else prev.get("hermes_analytics", {})
                ),
            }
        except (ConfigEntryAuthFailed, UpdateFailed, UpdateFailedUnreachable):
            raise
        except AegisBotApiClientAuthenticationError as error:
            raise ConfigEntryAuthFailed(f"Authentication failed: {error}") from error
        except (
            AegisBotApiClientCommunicationError,
            TimeoutError,
            aiohttp.ClientError,
        ) as error:
            raise UpdateFailedUnreachable(
                f"Error communicating with API: {error}"
            ) from error
        except AegisBotApiClientError as error:
            raise UpdateFailed(f"Error communicating with API: {error}") from error
        except Exception as error:
            raise UpdateFailed(f"Unexpected error: {error}") from error
