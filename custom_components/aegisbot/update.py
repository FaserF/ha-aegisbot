"""Native self-update entity for this Home Assistant integration."""

from __future__ import annotations

from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import AegisBotConfigEntry
from .self_update_base import async_setup_self_update

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: AegisBotConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the native self-update entity."""
    await async_setup_self_update(hass, entry, async_add_entities)
