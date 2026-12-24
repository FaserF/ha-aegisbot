"""Switch platform for AegisBot integration."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import (
    AegisBotDataCoordinator,
    build_group_device_info,
    get_system_device_id,
)

LOCK_TYPES = [
    "media",
    "links",
    "rtl",
    "stickers",
    "gifs",
    "documents",
    "voice",
    "video_notes",
    "contacts",
    "location",
    "games",
    "polls",
    "inline",
    "buttons",
    "forwards",
    "commands",
    "emails",
    "usernames",
    "markdown",
    "invites",
]


class AegisBotGroupLockSwitch(CoordinatorEntity[AegisBotDataCoordinator], SwitchEntity):
    """Representation of an AegisBot group lock switch."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: AegisBotDataCoordinator,
        entry: ConfigEntry,
        group_id: int,
        lock_type: str,
        parent_device_id: str | None = None,
    ) -> None:
        """Initialize the group lock switch."""
        super().__init__(coordinator)
        self._group_id = group_id
        self._lock_type = lock_type
        self._attr_unique_id = f"{entry.entry_id}_{group_id}_lock_{lock_type}"
        self._attr_translation_key = f"lock_{lock_type}"

        group_data = (coordinator.data or {}).get("groups", {}).get(group_id, {})
        group_title = group_data.get("title", f"Group {group_id}")

        self._attr_device_info = build_group_device_info(
            entry, group_id, group_title, parent_device_id
        )

        # Disable niche locks by default to keep HA UI clean
        if lock_type not in ["media", "links"]:
            self._attr_entity_registry_enabled_default = False

    @property
    def name(self) -> str:
        """Return the name of the switch."""
        return f"Lock {self._lock_type.capitalize()}"

    @property
    def is_on(self) -> bool:
        """Return true if the lock is active."""
        locks = (self.coordinator.data or {}).get("locks", {}).get(self._group_id, {})
        if isinstance(locks, dict):
            return bool(locks.get(self._lock_type, False))
        if isinstance(locks, list):
            return self._lock_type in locks
        return False

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn the lock on."""
        await self.coordinator.api.async_toggle_lock(
            self._group_id, self._lock_type, True
        )
        await self.coordinator.async_request_refresh()

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn the lock off."""
        await self.coordinator.api.async_toggle_lock(
            self._group_id, self._lock_type, False
        )
        await self.coordinator.async_request_refresh()


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up AegisBot switches from a config entry."""
    coordinator: AegisBotDataCoordinator = hass.data[DOMAIN][entry.entry_id]

    parent_device_id = get_system_device_id(hass, entry)
    known_groups: set[int] = set()

    @callback
    def _async_add_group_switches() -> None:
        """Add switches for new groups."""
        if not coordinator.data:
            return
        new_entities: list[SwitchEntity] = []
        for group_id in coordinator.data.get("groups", {}):
            if group_id not in known_groups:
                for lock_type in LOCK_TYPES:
                    new_entities.append(
                        AegisBotGroupLockSwitch(
                            coordinator, entry, group_id, lock_type, parent_device_id
                        )
                    )
                known_groups.add(group_id)
        if new_entities:
            async_add_entities(new_entities)

    entry.async_on_unload(coordinator.async_add_listener(_async_add_group_switches))
    _async_add_group_switches()
