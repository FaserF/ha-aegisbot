"""The AegisBot integration."""

from __future__ import annotations

import asyncio
import hashlib
import hmac
import json
import logging
import secrets
from typing import Any

from aiohttp import web
from homeassistant.components import webhook
from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.const import EVENT_HOMEASSISTANT_STARTED, Platform
from homeassistant.core import Event, HomeAssistant, ServiceCall

from .const import (
    ALLOWED_WEBHOOK_EVENTS,
    CONF_ALLOWED_CHAT_IDS,
    CONF_AUTO_SYNC_COMMANDS,
    CONF_BOT,
    CONF_BOT_ID,
    CONF_DEFAULT_BOT_ID,
    CONF_ENABLE_TELEGRAM_PROXY,
    CONF_IGNORED_COMMANDS,
    CONF_WEBHOOK_ID,
    CONF_WEBHOOK_SECRET,
    DOMAIN,
    EVENT_AEGISBOT_TEXT,
    WEBHOOK_SECRET_HEADER,
    WEBHOOK_SIGNATURE_HEADER,
)
from .coordinator import AegisBotDataCoordinator
from .pii_migration import async_sanitize_entry_and_registry
from .services import async_remove_all_services, register_admin_services

type AegisBotConfigEntry = ConfigEntry[AegisBotDataCoordinator]

_LOGGER = logging.getLogger(__name__)

EVENT_AUTOMATION_RELOADED = "automation_reloaded"

CORE_PLATFORMS: list[Platform] = [
    Platform.SENSOR,
    Platform.BINARY_SENSOR,
    Platform.SWITCH,
    Platform.BUTTON,
    Platform.SELECT,
    Platform.UPDATE,
]


def _verify_webhook_auth(
    request: web.Request,
    raw_body: bytes,
    webhook_secret: str,
) -> bool:
    """Verify HMAC-SHA256 signature or shared secret header in constant time."""
    if not webhook_secret:
        return False

    headers = getattr(request, "headers", None) or {}
    sig_header = headers.get(WEBHOOK_SIGNATURE_HEADER) or headers.get(
        WEBHOOK_SIGNATURE_HEADER.lower()
    )
    if isinstance(sig_header, str) and sig_header.strip():
        provided = sig_header.strip()
        if provided.lower().startswith("sha256="):
            provided = provided[7:]
        expected = hmac.new(
            webhook_secret.encode("utf-8"),
            raw_body,
            hashlib.sha256,
        ).hexdigest()
        return hmac.compare_digest(expected.lower(), provided.lower())

    secret_header = headers.get(WEBHOOK_SECRET_HEADER) or headers.get(
        WEBHOOK_SECRET_HEADER.lower()
    )
    if isinstance(secret_header, str) and secret_header:
        return hmac.compare_digest(webhook_secret, secret_header)

    return False


def _ensure_webhook_credentials(
    hass: HomeAssistant, entry: ConfigEntry
) -> tuple[str, str]:
    """Return existing cryptographic webhook credentials or generate and persist them."""
    webhook_id = entry.data.get(CONF_WEBHOOK_ID)
    webhook_secret = entry.data.get(CONF_WEBHOOK_SECRET)
    updates: dict[str, Any] = {}
    if not webhook_id:
        webhook_id = webhook.async_generate_id()
        updates[CONF_WEBHOOK_ID] = webhook_id
    if not webhook_secret:
        webhook_secret = secrets.token_urlsafe(32)
        updates[CONF_WEBHOOK_SECRET] = webhook_secret
    if updates:
        hass.config_entries.async_update_entry(entry, data={**entry.data, **updates})
    return str(webhook_id), str(webhook_secret)


async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload config entry when options change."""
    if entry.state is ConfigEntryState.LOADED:
        await hass.config_entries.async_reload(entry.entry_id)


def _discover_automation_commands(
    hass: HomeAssistant,
    ignored_set: set[str],
) -> dict[str, str]:
    """Scan Home Assistant automations for Telegram command triggers."""
    discovered: dict[str, str] = {}
    raw_configs = hass.data.get("automation_config") or []
    if isinstance(raw_configs, dict):
        raw_configs = list(raw_configs.values())

    def _collect_from_triggers(triggers: Any, alias: str) -> None:
        if isinstance(triggers, dict):
            triggers = [triggers]
        if not isinstance(triggers, list):
            return
        for trig in triggers:
            if not isinstance(trig, dict):
                continue
            if trig.get("event_type") not in ("aegisbot_command", "telegram_command"):
                continue
            if "platform" in trig and trig.get("platform") != "event":
                continue
            ev_data = trig.get("event_data") or {}
            cmd = ev_data.get("command")
            if not cmd:
                continue
            clean_cmd = str(cmd).lstrip("/").split("@")[0].strip().lower()
            if (
                clean_cmd
                and clean_cmd not in ignored_set
                and clean_cmd not in discovered
            ):
                discovered[clean_cmd] = alias or f"Command /{clean_cmd}"

    for auto_conf in raw_configs:
        if not isinstance(auto_conf, dict):
            continue
        alias = auto_conf.get("alias") or auto_conf.get("description") or ""
        _collect_from_triggers(
            auto_conf.get("trigger") or auto_conf.get("triggers") or [],
            alias,
        )

    for state in hass.states.async_all("automation"):
        desc = state.attributes.get("friendly_name") or state.entity_id
        _collect_from_triggers(state.attributes.get("triggers") or [], desc)

    return discovered


async def async_setup_entry(hass: HomeAssistant, entry: AegisBotConfigEntry) -> bool:
    """Set up AegisBot from a config entry."""
    await async_sanitize_entry_and_registry(
        hass,
        entry,
        "AegisBot",
        pii_pattern=r"(?i)(?:https?://|[a-z0-9._%+-]+@[a-z0-9.-]+|\.tailnet\.|\b(?:10\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])|192\.168|100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7]))\.\d{1,3}\.\d{1,3}\b)",
    )
    webhook_id, webhook_secret = _ensure_webhook_credentials(hass, entry)

    coordinator = AegisBotDataCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()

    entry.runtime_data = coordinator
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))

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

    allowed_chat_ids = entry.options.get(
        CONF_ALLOWED_CHAT_IDS, entry.data.get(CONF_ALLOWED_CHAT_IDS, [])
    )
    if isinstance(allowed_chat_ids, str):
        allowed_chat_ids = [x.strip() for x in allowed_chat_ids.split(",") if x.strip()]

    async def handle_webhook(
        hass: HomeAssistant, _webhook_id: str, request: web.Request
    ) -> web.Response:
        """Handle incoming authenticated webhook requests from AegisBot."""
        try:
            raw_body = await request.read()
        except Exception as err:
            _LOGGER.debug("Failed to read webhook body: %s", err)
            return web.Response(status=400, text="Invalid request body")

        if not _verify_webhook_auth(request, raw_body, webhook_secret):
            _LOGGER.warning("Rejected unauthorized AegisBot webhook request")
            return web.Response(status=401, text="Unauthorized")

        try:
            payload = json.loads(raw_body.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            return web.Response(status=400, text="Invalid JSON")

        if not isinstance(payload, dict):
            return web.Response(status=400, text="Invalid payload")

        event_type = payload.get("event_type") or EVENT_AEGISBOT_TEXT
        if not isinstance(event_type, str) or event_type not in ALLOWED_WEBHOOK_EVENTS:
            _LOGGER.warning(
                "Rejected disallowed AegisBot webhook event: %s", event_type
            )
            return web.Response(status=403, text="Event type not allowed")

        event_data = payload.get("event_data") or payload.get("data") or payload
        if not isinstance(event_data, dict):
            event_data = {"value": event_data}
        hass.bus.async_fire(event_type, event_data)
        if event_type == "aegisbot_telegram_command":
            hass.bus.async_fire("hermes_telegram_command", event_data)
        elif event_type == "aegisbot_telegram_callback":
            hass.bus.async_fire("hermes_telegram_callback", event_data)
        return web.Response(status=200, text="OK")

    try:
        webhook.async_register(
            hass,
            DOMAIN,
            "AegisBot Webhook",
            webhook_id,
            handle_webhook,
        )
    except ValueError as ex:
        _LOGGER.debug("Webhook registration notice: %s", ex)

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
                webhook_secret=webhook_secret,
            )
            remote_chats = await coordinator.api.async_telegram_get_allowed_chats()
            if remote_chats and not allowed_chat_ids:
                new_opts = dict(entry.options)
                new_opts[CONF_ALLOWED_CHAT_IDS] = remote_chats
                hass.config_entries.async_update_entry(entry, options=new_opts)
        except Exception as err:  # noqa: BLE001
            _LOGGER.debug("Initial AegisBot webhook sync failed: %s", err)

    entry.async_create_background_task(
        hass, _sync_with_aegisbot(), f"{DOMAIN}_webhook_sync_{entry.entry_id}"
    )

    async def _async_scan_and_sync_commands() -> None:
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
        discovered = _discover_automation_commands(hass, ignored_set)
        if not discovered:
            return
        payload_cmds = [
            {"command": cmd, "description": desc[:256]}
            for cmd, desc in discovered.items()
        ]
        try:
            await coordinator.api.async_sync_commands(
                commands=payload_cmds,
                bot_id=default_bot_id,
            )
            _LOGGER.info(
                "Auto-synced %d automation commands to AegisBot: %s",
                len(payload_cmds),
                list(discovered.keys()),
            )
        except Exception as ex:  # noqa: BLE001
            _LOGGER.debug("Failed to auto-sync commands to AegisBot: %s", ex)

    async def _on_automation_reloaded(_event: Event) -> None:
        await _async_scan_and_sync_commands()

    entry.async_on_unload(
        hass.bus.async_listen(EVENT_AUTOMATION_RELOADED, _on_automation_reloaded)
    )

    async def _async_deferred_command_sync() -> None:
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

    register_admin_services(hass, coordinator)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: AegisBotConfigEntry) -> bool:
    """Unload a config entry."""
    webhook_id = entry.data.get(CONF_WEBHOOK_ID)
    if webhook_id:
        try:
            webhook.async_unregister(hass, webhook_id)
        except Exception as err:  # noqa: BLE001
            _LOGGER.debug("Failed to unregister webhook %s: %s", webhook_id, err)

    enable_telegram_proxy = entry.options.get(
        CONF_ENABLE_TELEGRAM_PROXY,
        entry.data.get(CONF_ENABLE_TELEGRAM_PROXY, True),
    )
    platforms = list(CORE_PLATFORMS)
    if enable_telegram_proxy:
        platforms.append(Platform.NOTIFY)

    if unload_ok := await hass.config_entries.async_unload_platforms(entry, platforms):
        remaining_loaded = [
            e
            for e in hass.config_entries.async_entries(DOMAIN)
            if e.entry_id != entry.entry_id and e.state is ConfigEntryState.LOADED
        ]
        if not remaining_loaded:
            async_remove_all_services(hass)

    return unload_ok
