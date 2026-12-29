"""Select platform for AegisBot Hermes Connector mode and persona control."""

from __future__ import annotations

from typing import Any

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import AegisBotConfigEntry
from .const import DOMAIN, HERMES_CONNECTOR_MODES, HERMES_PERSONAS
from .coordinator import AegisBotDataCoordinator

PARALLEL_UPDATES = 1


class _BaseHermesSelect(CoordinatorEntity[AegisBotDataCoordinator], SelectEntity):
    """Shared base entity for Hermes Connector select controls."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: AegisBotDataCoordinator,
        entry: ConfigEntry,
        key: str,
        name: str,
        icon: str,
        options: tuple[str, ...],
    ) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_translation_key = key
        self._attr_name = name
        self._attr_icon = icon
        self._attr_options = list(options)
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="AegisBot System",
            manufacturer="AegisBot",
            entry_type=DeviceEntryType.SERVICE,
        )

    def _active_config(self) -> dict[str, Any]:
        hc = (self.coordinator.data or {}).get("hermes_connector") or {}
        configs = hc.get("configs") or []
        return dict(configs[0]) if configs and isinstance(configs[0], dict) else {}

    async def _push_patch(self, patch: dict[str, Any]) -> None:
        current = self._active_config()
        payload = {
            "bot_id": int(current.get("bot_id") or 1),
            "enabled": bool(current.get("enabled", True)),
            "default_mode": str(current.get("default_mode") or "bridge_learning"),
            "pipeline_flags": dict(current.get("pipeline_flags") or {}),
            "active_persona": str(current.get("active_persona") or "hermes"),
            "reply_footer_enabled": bool(current.get("reply_footer_enabled", True)),
            "footer_show_savings": bool(current.get("footer_show_savings", True)),
            "topic_routing_enabled": bool(current.get("topic_routing_enabled", True)),
            "feedback_buttons_enabled": bool(
                current.get("feedback_buttons_enabled", True)
            ),
            "owner_user_ids": list(current.get("owner_user_ids") or []),
            "home_chat_id": current.get("home_chat_id"),
            **patch,
        }
        await self.coordinator.api.async_update_hermes_connector_config(payload)
        await self.coordinator.async_request_refresh()


class AegisBotHermesModeSelect(_BaseHermesSelect):
    """Select the active 6-mode AegisBot Hermes Connector mode."""

    def __init__(
        self, coordinator: AegisBotDataCoordinator, entry: ConfigEntry
    ) -> None:
        super().__init__(
            coordinator,
            entry,
            key="hermes_connector_mode",
            name="Hermes Connector Mode",
            icon="mdi:swap-horizontal-bold",
            options=HERMES_CONNECTOR_MODES,
        )

    @property
    def current_option(self) -> str | None:
        val = str(self._active_config().get("default_mode") or "bridge_learning")
        return val if val in HERMES_CONNECTOR_MODES else "bridge_learning"

    async def async_select_option(self, option: str) -> None:
        await self._push_patch({"default_mode": option})


class AegisBotHermesPersonaSelect(_BaseHermesSelect):
    """Select the active Hermes specialist persona."""

    def __init__(
        self, coordinator: AegisBotDataCoordinator, entry: ConfigEntry
    ) -> None:
        super().__init__(
            coordinator,
            entry,
            key="hermes_active_persona",
            name="Hermes Active Persona",
            icon="mdi:account-cog",
            options=HERMES_PERSONAS,
        )

    @property
    def current_option(self) -> str | None:
        val = str(self._active_config().get("active_persona") or "hermes")
        return val if val in HERMES_PERSONAS else "hermes"

    async def async_select_option(self, option: str) -> None:
        await self._push_patch({"active_persona": option})


async def async_setup_entry(
    hass: HomeAssistant,
    entry: AegisBotConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up AegisBot select entities."""
    coordinator = entry.runtime_data
    async_add_entities(
        [
            AegisBotHermesModeSelect(coordinator, entry),
            AegisBotHermesPersonaSelect(coordinator, entry),
        ]
    )
