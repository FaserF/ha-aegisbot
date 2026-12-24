"""Tests for AegisBot switch platform (all 20 group locks)."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch

from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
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


async def test_group_child_devices_and_all_sixty_lock_switches(hass, mock_api) -> None:
    """Ensure 3 existing child group devices register all 60 switches incl. invites."""
    groups = [
        {"group_id": -1001, "title": "Group One", "platform": "telegram"},
        {"group_id": -1002, "title": "Group Two", "platform": "telegram"},
        {"group_id": -1003, "title": "Group Three", "platform": "telegram"},
    ]
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={"url": "http://example.com", "api_key": "api_key"},
        entry_id="child_test",
    )
    entry.add_to_hass(hass)

    dev_reg = dr.async_get(hass)
    parent = dev_reg.async_get_or_create(
        config_entry_id=entry.entry_id,
        identifiers={(DOMAIN, entry.entry_id)},
        name="AegisBot System",
        manufacturer="AegisBot",
        entry_type=dr.DeviceEntryType.SERVICE,
    )
    for g in groups:
        dev_reg.async_get_or_create_child(
            config_entry_id=entry.entry_id,
            identifiers={(DOMAIN, f"{entry.entry_id}_group_{g['group_id']}")},
            name=f"Group: {g['title']}",
            parent_device_id=parent.id,
        )

    with patch(
        "custom_components.aegisbot.coordinator.AegisBotApiClient",
        return_value=mock_api,
    ):
        mock_api.async_get_data.return_value = {"status": "healthy"}
        mock_api.async_get_stats.return_value = {"data": {"protected_groups": 3}}
        mock_api.async_get_group_health.return_value = groups
        mock_api.async_get_all_locks.return_value = [
            {"group_id": g["group_id"], "locks": {}} for g in groups
        ]
        mock_api.async_get_security_intel.return_value = {"data": {"stats": {}}}
        mock_api.async_get_maintenance_status.return_value = {"data": {}}
        mock_api.async_get_whatsapp_status.return_value = {"data": {}}

        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()

    ent_reg = er.async_get(hass)
    switches = [
        ent
        for ent in er.async_entries_for_config_entry(ent_reg, entry.entry_id)
        if ent.domain == "switch"
    ]
    assert len(switches) == 60
    invites = [ent for ent in switches if ent.unique_id.endswith("_lock_invites")]
    assert len(invites) == 3

    for g in groups:
        child = dev_reg.async_get_child_device_by_identifier(
            (DOMAIN, f"{entry.entry_id}_group_{g['group_id']}"),
            entry.entry_id,
        )
        assert child is not None
        assert child.parent_device_id == parent.id
