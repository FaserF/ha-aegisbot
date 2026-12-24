"""Admin service handlers and lifecycle helpers for AegisBot."""

from __future__ import annotations

from typing import Any

from homeassistant.core import (
    HomeAssistant,
    ServiceCall,
    ServiceResponse,
    SupportsResponse,
)

from .const import DOMAIN
from .coordinator import AegisBotDataCoordinator

ADMIN_SERVICE_NAMES: tuple[str, ...] = (
    "ban_user",
    "unban_user",
    "mute_user",
    "warn_user",
    "broadcast",
    "adjust_reputation",
    "apply_preset",
    "sync_filters",
    "maintenance_vacuum",
    "maintenance_cleanup",
    "maintenance_purge",
    "maintenance_live_test",
    "mark_notifications_read",
    "whatsapp_action",
    "smart_notify",
    "upsert_live_card",
    "send_checklist",
    "ci_webhook",
)


def register_admin_services(
    hass: HomeAssistant,
    coordinator: AegisBotDataCoordinator,
) -> None:
    """Register AegisBot administration services."""

    async def handle_ban_user(call: ServiceCall) -> None:
        await coordinator.api.async_ban_user(
            call.data["group_id"],
            call.data["user_id"],
            call.data.get("duration"),
            call.data.get("reason"),
        )

    async def handle_unban_user(call: ServiceCall) -> None:
        await coordinator.api.async_unban_user(
            call.data["group_id"],
            call.data["user_id"],
        )

    async def handle_mute_user(call: ServiceCall) -> None:
        await coordinator.api.async_mute_user(
            call.data["group_id"],
            call.data["user_id"],
            call.data["duration"],
            call.data.get("reason"),
        )

    async def handle_warn_user(call: ServiceCall) -> None:
        await coordinator.api.async_warn_user(
            call.data["group_id"],
            call.data["user_id"],
            call.data["reason"],
        )

    async def handle_broadcast(call: ServiceCall) -> None:
        await coordinator.api.async_broadcast(
            text=call.data["text"],
            group_ids=call.data.get("group_ids"),
            platform=call.data.get("platform"),
        )

    async def handle_adjust_reputation(call: ServiceCall) -> None:
        await coordinator.api.async_adjust_reputation(
            user_id=call.data["user_id"],
            delta=call.data["delta"],
            reason=call.data.get("reason"),
            group_id=call.data.get("group_id"),
        )

    async def handle_apply_preset(call: ServiceCall) -> None:
        await coordinator.api.async_apply_preset(
            group_id=call.data["group_id"],
            preset_name=call.data["preset_name"],
        )
        await coordinator.async_request_refresh()

    async def handle_maintenance_cleanup(call: ServiceCall) -> None:
        await coordinator.api.async_maintenance_cleanup(days=call.data.get("days"))
        await coordinator.async_request_refresh()

    async def handle_maintenance_purge(call: ServiceCall) -> None:
        await coordinator.api.async_maintenance_purge(group_id=call.data["group_id"])
        await coordinator.async_request_refresh()

    async def handle_mark_notifications_read(call: ServiceCall) -> None:
        await coordinator.api.async_mark_notifications_read(
            notification_ids=call.data.get("notification_ids")
        )

    async def handle_whatsapp_action(call: ServiceCall) -> None:
        await coordinator.api.async_whatsapp_action(
            action=call.data["action"],
            data=call.data.get("data"),
        )
        await coordinator.async_request_refresh()

    async def handle_maintenance_vacuum(call: ServiceCall) -> None:
        await coordinator.api.async_maintenance_vacuum()
        await coordinator.async_request_refresh()

    async def handle_maintenance_live_test(call: ServiceCall) -> None:
        await coordinator.api.async_maintenance_live_test()
        await coordinator.async_request_refresh()

    async def handle_sync_filters(call: ServiceCall) -> None:
        await coordinator.api.async_sync_filters()
        await coordinator.async_request_refresh()

    async def handle_smart_notify(call: ServiceCall) -> ServiceResponse:
        res = await coordinator.api.async_hermes_smart_notify(dict(call.data))
        return {"success": True, **(res if isinstance(res, dict) else {})}

    async def handle_upsert_live_card(call: ServiceCall) -> ServiceResponse:
        res = await coordinator.api.async_hermes_upsert_live_card(dict(call.data))
        return {"success": True, **(res if isinstance(res, dict) else {})}

    async def handle_send_checklist(call: ServiceCall) -> ServiceResponse:
        res = await coordinator.api.async_hermes_send_checklist(dict(call.data))
        return {"success": True, **(res if isinstance(res, dict) else {})}

    async def handle_ci_webhook(call: ServiceCall) -> ServiceResponse:
        res = await coordinator.api.async_hermes_ci_webhook(dict(call.data))
        return {"success": True, **(res if isinstance(res, dict) else {})}

    handlers: dict[str, Any] = {
        "ban_user": handle_ban_user,
        "unban_user": handle_unban_user,
        "mute_user": handle_mute_user,
        "warn_user": handle_warn_user,
        "broadcast": handle_broadcast,
        "adjust_reputation": handle_adjust_reputation,
        "apply_preset": handle_apply_preset,
        "sync_filters": handle_sync_filters,
        "maintenance_vacuum": handle_maintenance_vacuum,
        "maintenance_cleanup": handle_maintenance_cleanup,
        "maintenance_purge": handle_maintenance_purge,
        "maintenance_live_test": handle_maintenance_live_test,
        "mark_notifications_read": handle_mark_notifications_read,
        "whatsapp_action": handle_whatsapp_action,
        "smart_notify": handle_smart_notify,
        "upsert_live_card": handle_upsert_live_card,
        "send_checklist": handle_send_checklist,
        "ci_webhook": handle_ci_webhook,
    }
    for name, handler in handlers.items():
        if name in ("smart_notify", "upsert_live_card", "send_checklist", "ci_webhook"):
            hass.services.async_register(
                DOMAIN,
                name,
                handler,
                supports_response=SupportsResponse.OPTIONAL,
            )
        else:
            hass.services.async_register(DOMAIN, name, handler)


def async_remove_all_services(hass: HomeAssistant) -> None:
    """Remove all registered services for the AegisBot domain."""
    for service_name in list(hass.services.async_services().get(DOMAIN, {})):
        hass.services.async_remove(DOMAIN, service_name)
