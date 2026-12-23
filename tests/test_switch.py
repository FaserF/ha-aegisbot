"""Tests for AegisBot switch platform (all 20 group locks)."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock

from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.aegisbot.const import DOMAIN
from custom_components.aegisbot.switch import LOCK_TYPES, AegisBotGroupLockSwitch


async def test_all_twenty_lock_types_registered() -> None:
    """Ensure all 20 locks including invites are defined."""
    assert len(LOCK_TYPES) == 20
    assert "invites" in LOCK_TYPES
    assert "buttons" in LOCK_TYPES
    assert "markdown" in LOCK_TYPES


async def test_lock_switch_state_and_toggle() -> None:
    """Ensure lock switch reflects coordinator state and calls toggle API."""
    coordinator = MagicMock()
    coordinator.data = {
        "groups": {-100123: {"title": "Test Group"}},
        "locks": {-100123: {"invites": True}},
    }
    coordinator.api = MagicMock()
    coordinator.api.async_toggle_lock = AsyncMock()
    coordinator.async_request_refresh = AsyncMock()

    entry = MockConfigEntry(
        domain=DOMAIN,
        data={"url": "http://example.com", "api_key": "k"},
        entry_id="e1",
    )
    switch = AegisBotGroupLockSwitch(coordinator, entry, -100123, "invites")
    assert switch.is_on is True
    assert switch.unique_id == "e1_-100123_lock_invites"

    await switch.async_turn_off()
    coordinator.api.async_toggle_lock.assert_awaited_once_with(
        -100123, "invites", False
    )
    coordinator.async_request_refresh.assert_awaited_once()

    await switch.async_turn_on()
    coordinator.api.async_toggle_lock.assert_awaited_with(-100123, "invites", True)
