"""The AegisBot integration."""

from __future__ import annotations

import logging
from typing import Any

from aiohttp import web
from homeassistant.components import webhook
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import Event, HomeAssistant, ServiceCall
from homeassistant.helpers.discovery import async_load_platform

from .const import (
    CONF_ALLOWED_CHAT_IDS,
    CONF_AUTO_SYNC_COMMANDS,
    CONF_BOT,
    CONF_BOT_ID,
    CONF_DEFAULT_BOT_ID,
    CONF_ENABLE_TELEGRAM_PROXY,
    CONF_IGNORED_COMMANDS,
    CONF_WEBHOOK_ID,
    DOMAIN,
    EVENT_AEGISBOT_TEXT,
)
from .coordinator import AegisBotDataCoordinator

_LOGGER = logging.getLogger(__name__)

EVENT_AUTOMATION_RELOADED = "automation_reloaded"

CORE_PLATFORMS: list[Platform] = [
    Platform.SENSOR,
    Platform.BINARY_SENSOR,
    Platform.SWITCH,
    Platform.BUTTON,
    Platform.UPDATE,
]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up AegisBot from a config entry."""
    coordinator = AegisBotDataCoordinator(hass, entry)

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator

    enable_telegram_proxy = entry.options.get(
        CONF_ENABLE_TELEGRAM_PROXY,
        entry.data.get(CONF_ENABLE_TELEGRAM_PROXY, True),
    )
    auto_sync_commands = entry.options.get(
        CONF_AUTO_SYNC_COMMANDS,
        entry.data.get(CONF_AUTO_SYNC_COMMANDS, True),
    )
    default_bot_id = entry.options.get(
        CONF_DEFAULT_BOT_ID,
        entry.data.get(CONF_DEFAULT_BOT_ID),
    )

    platforms = list(CORE_PLATFORMS)
    if enable_telegram_proxy:
        platforms.append(Platform.NOTIFY)

    await hass.config_entries.async_forward_entry_setups(entry, platforms)

    entry.async_create_background_task(
        hass,
        coordinator.async_refresh(),
        f"{DOMAIN}_first_refresh_{entry.entry_id}",
    )

    # Allowed Chat IDs resolution
    allowed_chat_ids = entry.options.get(
        CONF_ALLOWED_CHAT_IDS, entry.data.get(CONF_ALLOWED_CHAT_IDS, [])
    )
    if isinstance(allowed_chat_ids, str):
        allowed_chat_ids = [x.strip() for x in allowed_chat_ids.split(",") if x.strip()]

    # Load Notify platform if enabled
    if enable_telegram_proxy:
        discovery_info = {
            "entry_id": entry.entry_id,
            CONF_ALLOWED_CHAT_IDS: allowed_chat_ids,
            CONF_DEFAULT_BOT_ID: default_bot_id,
        }
        entry.async_create_background_task(
            hass,
            async_load_platform(hass, Platform.NOTIFY, DOMAIN, discovery_info, {}),
            f"{DOMAIN}_notify_platform_{entry.entry_id}",
        )

    # Webhook Setup for Real-time AegisBot Events
    webhook_id = entry.data.get(CONF_WEBHOOK_ID) or f"{DOMAIN}_{entry.entry_id}"

    async def handle_webhook(
        hass: HomeAssistant, webhook_id: str, request: web.Request
    ) -> web.Response:
        """Handle incoming webhook requests from AegisBot."""
        try:
            payload = await request.json()
        except Exception:
            return web.Response(status=400, text="Invalid JSON")

        event_type = payload.get("event_type")
        event_data = payload.get("event_data") or payload.get("data") or payload

        if event_type:
            hass.bus.async_fire(event_type, event_data)
        else:
            hass.bus.async_fire(EVENT_AEGISBOT_TEXT, event_data)

        return web.Response(status=200, text="OK")

    try:
        webhook.async_register(
            hass,
            DOMAIN,
            "AegisBot Webhook",
            webhook_id,
            handle_webhook,
        )
    except Exception as ex:
        _LOGGER.debug("Webhook registration notice: %s", ex)

    # Sync Webhook & Allowed Chats to AegisBot in background
    async def _sync_with_aegisbot() -> None:
        try:
            api_conf = getattr(hass.config, "api", None)
            ha_url = (
                str(api_conf.base_url)
                if api_conf and hasattr(api_conf, "base_url")
                else None
            )
            await coordinator.api.async_register_ha_webhook(
                webhook_id=webhook_id,
                ha_url=ha_url,
                allowed_chat_ids=allowed_chat_ids,
            )
            remote_chats = await coordinator.api.async_telegram_get_allowed_chats()
            if remote_chats and not allowed_chat_ids:
                new_opts = dict(entry.options)
                new_opts[CONF_ALLOWED_CHAT_IDS] = remote_chats
                hass.config_entries.async_update_entry(entry, options=new_opts)
        except Exception as e:
            _LOGGER.debug("Initial AegisBot webhook sync failed: %s", e)

    entry.async_create_background_task(
        hass, _sync_with_aegisbot(), f"{DOMAIN}_webhook_sync"
    )

    # ------------------------------------------------------------------
    # Automation Command Scanner & Auto-Sync
    # ------------------------------------------------------------------

    async def _async_scan_and_sync_commands() -> None:
        """Scan Home Assistant automations for Telegram commands and sync to bot."""
        if not auto_sync_commands or not enable_telegram_proxy:
            return

        raw_ignored = entry.options.get(
            CONF_IGNORED_COMMANDS, entry.data.get(CONF_IGNORED_COMMANDS, "")
        )
        ignored_set: set[str] = (
            {x.strip().lstrip("/").lower() for x in raw_ignored.split(",") if x.strip()}
            if isinstance(raw_ignored, str)
            else {str(x).strip().lstrip("/").lower() for x in raw_ignored}
        )

        discovered_commands: dict[str, str] = {}

        # 1. Inspect automation config from hass.data
        raw_configs = hass.data.get("automation_config") or []
        if isinstance(raw_configs, dict):
            raw_configs = list(raw_configs.values())

        for auto_conf in raw_configs:
            if not isinstance(auto_conf, dict):
                continue
            triggers = auto_conf.get("trigger") or auto_conf.get("triggers") or []
            if isinstance(triggers, dict):
                triggers = [triggers]
            alias = auto_conf.get("alias") or auto_conf.get("description") or ""

            for trig in triggers:
                if not isinstance(trig, dict):
                    continue
                if trig.get("platform") == "event":
                    ev_type = trig.get("event_type")
                    if ev_type in ("aegisbot_command", "telegram_command"):
                        ev_data = trig.get("event_data") or {}
                        cmd = ev_data.get("command")
                        if cmd:
                            clean_cmd = (
                                str(cmd).lstrip("/").split("@")[0].strip().lower()
                            )
                            if (
                                clean_cmd
                                and clean_cmd not in ignored_set
                                and clean_cmd not in discovered_commands
                            ):
                                discovered_commands[clean_cmd] = (
                                    alias or f"Command /{clean_cmd}"
                                )

        # 2. Inspect entity states for automations
        for state in hass.states.async_all("automation"):
            desc = state.attributes.get("friendly_name") or state.entity_id
            # If trigger metadata is attached in attributes
            extra_triggers = state.attributes.get("triggers") or []
            for trig in extra_triggers:
                if isinstance(trig, dict) and trig.get("event_type") in (
                    "aegisbot_command",
                    "telegram_command",
                ):
                    ev_data = trig.get("event_data") or {}
                    cmd = ev_data.get("command")
                    if cmd:
                        clean_cmd = str(cmd).lstrip("/").split("@")[0].strip().lower()
                        if (
                            clean_cmd
                            and clean_cmd not in ignored_set
                            and clean_cmd not in discovered_commands
                        ):
                            discovered_commands[clean_cmd] = desc

        if discovered_commands:
            payload_cmds = [
                {"command": cmd, "description": desc[:256]}
                for cmd, desc in discovered_commands.items()
            ]
            try:
                await coordinator.api.async_sync_commands(
                    commands=payload_cmds,
                    bot_id=default_bot_id,
                )
                _LOGGER.info(
                    "Auto-synced %d automation commands to AegisBot: %s",
                    len(payload_cmds),
                    list(discovered_commands.keys()),
                )
            except Exception as ex:
                _LOGGER.debug("Failed to auto-sync commands to AegisBot: %s", ex)

    # Trigger scan on startup & on automation reloads
    async def _on_automation_reloaded(event: Event) -> None:
        await _async_scan_and_sync_commands()

    hass.bus.async_listen(EVENT_AUTOMATION_RELOADED, _on_automation_reloaded)

    async def _async_deferred_command_sync() -> None:
        import asyncio

        from homeassistant.const import EVENT_HOMEASSISTANT_STARTED

        if not hass.is_running:
            started = asyncio.Event()
            unsub = hass.bus.async_listen_once(
                EVENT_HOMEASSISTANT_STARTED, lambda _ev: started.set()
            )
            try:
                await asyncio.wait_for(started.wait(), timeout=120)
            except TimeoutError:
                unsub()
            await asyncio.sleep(2.0)
        await _async_scan_and_sync_commands()

    entry.async_create_background_task(
        hass,
        _async_deferred_command_sync(),
        f"{DOMAIN}_cmd_sync_{entry.entry_id}",
    )

    # ------------------------------------------------------------------
    # Service Handlers & Multi-Bot Resolution
    # ------------------------------------------------------------------

    def _resolve_target(call: ServiceCall) -> list[Any]:
        target = (
            call.data.get("target")
            or call.data.get("chat_id")
            or call.data.get("group_id")
            or allowed_chat_ids
        )
        if not target:
            return []
        return target if isinstance(target, list) else [target]

    def _resolve_bot(call: ServiceCall) -> int | str | None:
        data = call.data.get("data") or {}
        return (
            call.data.get(CONF_BOT)
            or call.data.get(CONF_BOT_ID)
            or data.get(CONF_BOT)
            or data.get(CONF_BOT_ID)
            or default_bot_id
        )

    if enable_telegram_proxy:
        from .telegram_proxy_register import register_telegram_proxy_services

        register_telegram_proxy_services(
            hass, coordinator, _resolve_target, _resolve_bot
        )

    # Legacy & Bot Administration Services
    async def handle_ban_user(call: ServiceCall) -> None:
        group_id = call.data["group_id"]
        user_id = call.data["user_id"]
        duration = call.data.get("duration")
        reason = call.data.get("reason")
        await coordinator.api.async_ban_user(group_id, user_id, duration, reason)

    async def handle_unban_user(call: ServiceCall) -> None:
        group_id = call.data["group_id"]
        user_id = call.data["user_id"]
        await coordinator.api.async_unban_user(group_id, user_id)

    async def handle_mute_user(call: ServiceCall) -> None:
        group_id = call.data["group_id"]
        user_id = call.data["user_id"]
        duration = call.data["duration"]
        reason = call.data.get("reason")
        await coordinator.api.async_mute_user(group_id, user_id, duration, reason)

    async def handle_warn_user(call: ServiceCall) -> None:
        group_id = call.data["group_id"]
        user_id = call.data["user_id"]
        reason = call.data["reason"]
        await coordinator.api.async_warn_user(group_id, user_id, reason)

    async def handle_broadcast(call: ServiceCall) -> None:
        text = call.data["text"]
        group_ids = call.data.get("group_ids")
        platform = call.data.get("platform")
        await coordinator.api.async_broadcast(
            text=text, group_ids=group_ids, platform=platform
        )

    async def handle_adjust_reputation(call: ServiceCall) -> None:
        user_id = call.data["user_id"]
        delta = call.data["delta"]
        reason = call.data.get("reason")
        group_id = call.data.get("group_id")
        await coordinator.api.async_adjust_reputation(
            user_id=user_id, delta=delta, reason=reason, group_id=group_id
        )

    async def handle_apply_preset(call: ServiceCall) -> None:
        group_id = call.data["group_id"]
        preset_name = call.data["preset_name"]
        await coordinator.api.async_apply_preset(
            group_id=group_id, preset_name=preset_name
        )
        await coordinator.async_request_refresh()

    async def handle_maintenance_cleanup(call: ServiceCall) -> None:
        days = call.data.get("days")
        await coordinator.api.async_maintenance_cleanup(days=days)
        await coordinator.async_request_refresh()

    async def handle_maintenance_purge(call: ServiceCall) -> None:
        group_id = call.data["group_id"]
        await coordinator.api.async_maintenance_purge(group_id=group_id)
        await coordinator.async_request_refresh()

    async def handle_mark_notifications_read(call: ServiceCall) -> None:
        notification_ids = call.data.get("notification_ids")
        await coordinator.api.async_mark_notifications_read(
            notification_ids=notification_ids
        )

    async def handle_whatsapp_action(call: ServiceCall) -> None:
        action = call.data["action"]
        data = call.data.get("data")
        await coordinator.api.async_whatsapp_action(action=action, data=data)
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

    # Register admin services
    hass.services.async_register(DOMAIN, "ban_user", handle_ban_user)
    hass.services.async_register(DOMAIN, "unban_user", handle_unban_user)
    hass.services.async_register(DOMAIN, "mute_user", handle_mute_user)
    hass.services.async_register(DOMAIN, "warn_user", handle_warn_user)
    hass.services.async_register(DOMAIN, "broadcast", handle_broadcast)
    hass.services.async_register(DOMAIN, "adjust_reputation", handle_adjust_reputation)
    hass.services.async_register(DOMAIN, "apply_preset", handle_apply_preset)
    hass.services.async_register(DOMAIN, "sync_filters", handle_sync_filters)
    hass.services.async_register(
        DOMAIN, "maintenance_vacuum", handle_maintenance_vacuum
    )
    hass.services.async_register(
        DOMAIN, "maintenance_cleanup", handle_maintenance_cleanup
    )
    hass.services.async_register(DOMAIN, "maintenance_purge", handle_maintenance_purge)
    hass.services.async_register(
        DOMAIN, "maintenance_live_test", handle_maintenance_live_test
    )
    hass.services.async_register(
        DOMAIN, "mark_notifications_read", handle_mark_notifications_read
    )
    hass.services.async_register(DOMAIN, "whatsapp_action", handle_whatsapp_action)

    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    webhook_id = entry.data.get(CONF_WEBHOOK_ID) or f"{DOMAIN}_{entry.entry_id}"
    try:
        webhook.async_unregister(hass, webhook_id)
    except Exception:
        pass

    enable_telegram_proxy = entry.options.get(
        CONF_ENABLE_TELEGRAM_PROXY,
        entry.data.get(CONF_ENABLE_TELEGRAM_PROXY, True),
    )
    platforms = list(CORE_PLATFORMS)
    if enable_telegram_proxy:
        platforms.append(Platform.NOTIFY)

    if unload_ok := await hass.config_entries.async_unload_platforms(entry, platforms):
        hass.data[DOMAIN].pop(entry.entry_id)

    return unload_ok
