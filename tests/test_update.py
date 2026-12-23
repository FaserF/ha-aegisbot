"""Tests for AegisBot update platform setup."""

from __future__ import annotations

from unittest.mock import AsyncMock, patch

from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.aegisbot.const import DOMAIN
from custom_components.aegisbot.update import async_setup_entry


async def test_update_platform_delegates_to_self_update(hass) -> None:
    """Ensure update platform calls shared self-update setup."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={"url": "http://example.com", "api_key": "k"},
        entry_id="upd_1",
    )
    add_entities = AsyncMock()
    with patch(
        "custom_components.aegisbot.update.async_setup_self_update",
        new=AsyncMock(),
    ) as mock_setup:
        await async_setup_entry(hass, entry, add_entities)
        mock_setup.assert_awaited_once_with(hass, entry, add_entities)
