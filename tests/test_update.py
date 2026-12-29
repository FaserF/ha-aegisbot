"""Tests for AegisBot update platform setup."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch

from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.aegisbot.const import DOMAIN
from custom_components.aegisbot.self_update_base import (
    async_setup_self_update,
    load_component_manifest,
)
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


async def test_self_update_loads_manifest_in_executor(hass) -> None:
    """Ensure async_setup_self_update avoids blocking manifest reads on loop."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={"url": "http://example.com", "api_key": "k"},
        entry_id="upd_exec",
    )
    added: list[object] = []
    fake_manifest = {
        "domain": DOMAIN,
        "name": "AegisBot",
        "version": "1.0.4-dev0",
        "documentation": "https://github.com/FaserF/ha-aegisbot",
    }
    exec_spy = AsyncMock(return_value=fake_manifest)
    with (
        patch(
            "custom_components.aegisbot.self_update_base._MANIFEST_CACHE", {}
        ),
        patch.object(hass, "async_add_executor_job", exec_spy),
    ):
        result = await async_setup_self_update(
            hass, entry, MagicMock(side_effect=added.extend)
        )

    assert result is True
    assert len(added) == 1
    manifest_calls = [
        call for call in exec_spy.await_args_list if call.args[0] is load_component_manifest
    ]
    assert len(manifest_calls) == 1
