"""Notify platform for AegisBot (1:1 Telegram compatible)."""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.components.notify import (
    ATTR_DATA,
    ATTR_TARGET,
    ATTR_TITLE,
    BaseNotificationService,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.typing import ConfigType, DiscoveryInfoType

from . import AegisBotConfigEntry
from .const import CONF_ALLOWED_CHAT_IDS, CONF_DEFAULT_BOT_ID, DOMAIN
from .coordinator import AegisBotDataCoordinator

PARALLEL_UPDATES = 1

_LOGGER = logging.getLogger(__name__)


async def async_get_service(
    hass: HomeAssistant,
    config: ConfigType,
    discovery_info: DiscoveryInfoType | None = None,
) -> BaseNotificationService | None:
    """Get the AegisBot notification service."""
    if discovery_info is None:
        return None

    entry_id = discovery_info.get("entry_id")
    entry = hass.config_entries.async_get_entry(entry_id) if entry_id else None
    coordinator: AegisBotDataCoordinator | None = (
        getattr(entry, "runtime_data", None) if entry is not None else None
    )
    if not coordinator:
        return None

    default_chat_ids = discovery_info.get(CONF_ALLOWED_CHAT_IDS, [])
    default_bot_id = discovery_info.get(CONF_DEFAULT_BOT_ID)
    return AegisBotNotificationService(
        coordinator=coordinator,
        default_chat_ids=default_chat_ids,
        default_bot_id=default_bot_id,
    )


async def async_setup_entry(
    hass: HomeAssistant,
    entry: AegisBotConfigEntry,
    async_add_entities: Any,
) -> None:
    """Set up the notify entity platform for AegisBot."""
    from homeassistant.components.notify import NotifyEntity
    from homeassistant.helpers.device_registry import DeviceInfo

    coordinator = entry.runtime_data
    allowed_chat_ids = entry.options.get(
        CONF_ALLOWED_CHAT_IDS, entry.data.get(CONF_ALLOWED_CHAT_IDS, [])
    )
    if isinstance(allowed_chat_ids, str):
        allowed_chat_ids = [x.strip() for x in allowed_chat_ids.split(",") if x.strip()]
    default_bot_id = entry.options.get(
        CONF_DEFAULT_BOT_ID, entry.data.get(CONF_DEFAULT_BOT_ID)
    )
    service = AegisBotNotificationService(
        coordinator=coordinator,
        default_chat_ids=allowed_chat_ids,
        default_bot_id=default_bot_id,
    )

    class _AegisBotNotifyEntity(NotifyEntity):
        """HA 2026.12+ NotifyEntity exposing AegisBot Bot API 9.x notifications."""

        _attr_has_entity_name = True
        _attr_name = "Notifications"
        _attr_unique_id = f"{entry.entry_id}_notify"
        _attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="AegisBot System",
            manufacturer="AegisBot",
        )

        async def async_send_message(
            self,
            message: str,
            title: str | None = None,
            **kwargs: Any,
        ) -> None:
            """Send a Bot API 9.x notification message through AegisBot."""
            data: dict[str, Any] = dict(kwargs.get(ATTR_DATA) or {})
            for key in (
                "tag",
                "replace_tag",
                "expandable_details",
                "thread_id",
                "group_id",
                "message_thread_id",
                "copy_buttons",
                "feedback",
                "effect",
                "parse_mode",
            ):
                if key in kwargs and kwargs[key] is not None:
                    data.setdefault(key, kwargs[key])
            target = kwargs.get(ATTR_TARGET)
            if target is None and data.get("group_id") is not None:
                target = [data["group_id"]]
            await service.async_send_message(
                message=message,
                title=title,
                target=target,
                data=data,
            )

    async_add_entities([_AegisBotNotifyEntity()])


def _format_bot_api9_text(
    message: str,
    title: str | None,
    data: dict[str, Any],
) -> str:
    """Format HTML notification body with optional Bot API 9.x expandable block."""
    import html as _html

    base = f"<b>{title}</b>\n{message}" if title else message
    expandable = data.get("expandable_details")
    if expandable:
        summary = _html.escape(str(data.get("expandable_title") or "Details anzeigen"))
        details = _html.escape(str(expandable).strip())
        base = (
            f"{base}\n\n<blockquote expandable><b>{summary}</b>\n{details}</blockquote>"
        )
    return base


def _build_bot_api9_markup(
    data: dict[str, Any],
    inline_keyboard: Any,
    reply_markup: Any,
) -> tuple[Any, Any]:
    """Attach Bot API 9.x copy_text or default feedback buttons when requested."""
    if reply_markup is not None:
        return inline_keyboard, reply_markup
    copy_buttons = data.get("copy_buttons") or []
    feedback = bool(data.get("feedback", False))
    if not copy_buttons and not feedback:
        return inline_keyboard, reply_markup

    rows: list[list[dict[str, Any]]] = []
    if isinstance(inline_keyboard, list):
        for row in inline_keyboard:
            if isinstance(row, list):
                rows.append([btn for btn in row if isinstance(btn, dict)])
    if copy_buttons:
        copy_row: list[dict[str, Any]] = []
        for item in copy_buttons:
            if isinstance(item, dict) and item.get("text"):
                copy_row.append(
                    {
                        "text": str(item.get("label") or "📋 Kopieren"),
                        "copy_text": {"text": str(item["text"])[:256]},
                    }
                )
        if copy_row:
            rows.append(copy_row)
    if feedback:
        t = str(data.get("tag") or "alert")[:24]
        v1 = str(data.get("feedback_format") or "v2").lower() == "v1"
        rows.append([
            {"text": "👍 Hilfreich", "callback_data": (f"fb:{t}:useful" if v1 else f"fb:up:{t}")[:64]},
            {"text": "⏰ 2h Snooze", "callback_data": (f"fb:{t}:snooze_2h" if v1 else f"fb:snooze:{t}")[:64]},
            {"text": "🔇 Weniger", "callback_data": (f"fb:{t}:less" if v1 else f"fb:less:{t}")[:64]},
        ])
    return None, {"inline_keyboard": rows}


class AegisBotNotificationService(BaseNotificationService):
    """Implement the notification service for AegisBot."""

    def __init__(
        self,
        coordinator: AegisBotDataCoordinator,
        default_chat_ids: list[Any] | None = None,
        default_bot_id: int | str | None = None,
    ) -> None:
        """Initialize the service."""
        self.coordinator = coordinator
        self.api = coordinator.api
        self.default_chat_ids = default_chat_ids or []
        self.default_bot_id = default_bot_id
        self._tag_message_ids: dict[tuple[str, str], int] = {}

    async def async_send_message(
        self,
        message: str = "",
        **kwargs: Any,
    ) -> None:
        """Send a message to one or multiple Telegram targets."""
        targets = kwargs.get(ATTR_TARGET) or self.default_chat_ids
        if not targets:
            _LOGGER.warning("No target chat_id specified for AegisBot notification.")
            return

        if not isinstance(targets, list):
            targets = [targets]

        title = kwargs.get(ATTR_TITLE)
        data = kwargs.get(ATTR_DATA) or {}
        if not kwargs.get(ATTR_TARGET) and data.get("group_id") is not None:
            targets = [data["group_id"]]

        # Bot routing (specific bot selection or default bot fallback)
        target_bot = data.get("bot") or data.get("bot_id") or self.default_bot_id

        # Merge title, message, and optional Bot API 9.x expandable details
        full_text = _format_bot_api9_text(message, title, data)

        parse_mode = data.get("parse_mode", "HTML")
        inline_keyboard = data.get("inline_keyboard")
        keyboard = data.get("keyboard")
        reply_markup = data.get("reply_markup")
        inline_keyboard, reply_markup = _build_bot_api9_markup(
            data, inline_keyboard, reply_markup
        )
        disable_notification = data.get("disable_notification", False)
        reply_to_message_id = data.get("reply_to_message_id")
        message_thread_id = data.get("message_thread_id") or data.get("thread_id")
        tag = str(data.get("replace_tag") or data.get("tag") or "").strip() or None

        for target in targets:
            try:
                # 1. Photo
                if "photo" in data or (
                    "url" in data
                    and any(
                        data.get("url", "").endswith(ext)
                        for ext in [".jpg", ".jpeg", ".png", ".webp"]
                    )
                ):
                    photo_url = data.get("photo") or data.get("url")
                    caption = data.get("caption", full_text)
                    await self.api.async_telegram_send_photo(
                        chat_id=target,
                        file=photo_url,
                        caption=caption,
                        parse_mode=parse_mode,
                        reply_markup=reply_markup,
                        inline_keyboard=inline_keyboard,
                        keyboard=keyboard,
                        disable_notification=disable_notification,
                        reply_to_message_id=reply_to_message_id,
                        message_thread_id=message_thread_id,
                        bot_id=target_bot,
                    )
                # 2. Video
                elif "video" in data:
                    await self.api.async_telegram_send_video(
                        chat_id=target,
                        file=data["video"],
                        caption=data.get("caption", full_text),
                        parse_mode=parse_mode,
                        reply_markup=reply_markup,
                        inline_keyboard=inline_keyboard,
                        keyboard=keyboard,
                        disable_notification=disable_notification,
                        reply_to_message_id=reply_to_message_id,
                        message_thread_id=message_thread_id,
                        bot_id=target_bot,
                    )
                # 3. Document / File
                elif "document" in data or "file" in data:
                    doc_file = data.get("document") or data.get("file")
                    await self.api.async_telegram_send_document(
                        chat_id=target,
                        file=doc_file,
                        caption=data.get("caption", full_text),
                        parse_mode=parse_mode,
                        reply_markup=reply_markup,
                        inline_keyboard=inline_keyboard,
                        keyboard=keyboard,
                        disable_notification=disable_notification,
                        reply_to_message_id=reply_to_message_id,
                        message_thread_id=message_thread_id,
                        bot_id=target_bot,
                    )
                # 4. Animation / GIF
                elif "animation" in data:
                    await self.api.async_telegram_send_animation(
                        chat_id=target,
                        file=data["animation"],
                        caption=data.get("caption", full_text),
                        parse_mode=parse_mode,
                        reply_markup=reply_markup,
                        inline_keyboard=inline_keyboard,
                        keyboard=keyboard,
                        disable_notification=disable_notification,
                        reply_to_message_id=reply_to_message_id,
                        message_thread_id=message_thread_id,
                        bot_id=target_bot,
                    )
                # 5. Voice
                elif "voice" in data:
                    await self.api.async_telegram_send_voice(
                        chat_id=target,
                        file=data["voice"],
                        caption=data.get("caption", full_text),
                        parse_mode=parse_mode,
                        reply_markup=reply_markup,
                        inline_keyboard=inline_keyboard,
                        keyboard=keyboard,
                        disable_notification=disable_notification,
                        reply_to_message_id=reply_to_message_id,
                        message_thread_id=message_thread_id,
                        bot_id=target_bot,
                    )
                # 6. Audio Track
                elif "audio" in data:
                    await self.api.async_telegram_send_audio(
                        chat_id=target,
                        audio=data["audio"],
                        caption=data.get("caption", full_text),
                        parse_mode=parse_mode,
                        duration=data.get("duration"),
                        performer=data.get("performer"),
                        title=data.get("title"),
                        reply_markup=reply_markup,
                        inline_keyboard=inline_keyboard,
                        keyboard=keyboard,
                        disable_notification=disable_notification,
                        reply_to_message_id=reply_to_message_id,
                        message_thread_id=message_thread_id,
                        bot_id=target_bot,
                    )
                # 7. Sticker
                elif "sticker" in data:
                    await self.api.async_telegram_send_sticker(
                        chat_id=target,
                        sticker=data["sticker"],
                        reply_markup=reply_markup,
                        inline_keyboard=inline_keyboard,
                        keyboard=keyboard,
                        disable_notification=disable_notification,
                        reply_to_message_id=reply_to_message_id,
                        message_thread_id=message_thread_id,
                        bot_id=target_bot,
                    )
                # 8. Video Note (Telescope)
                elif "video_note" in data:
                    await self.api.async_telegram_send_video_note(
                        chat_id=target,
                        video_note=data["video_note"],
                        duration=data.get("duration"),
                        length=data.get("length"),
                        reply_markup=reply_markup,
                        inline_keyboard=inline_keyboard,
                        keyboard=keyboard,
                        disable_notification=disable_notification,
                        reply_to_message_id=reply_to_message_id,
                        message_thread_id=message_thread_id,
                        bot_id=target_bot,
                    )
                # 9. Dice
                elif "dice" in data:
                    await self.api.async_telegram_send_dice(
                        chat_id=target,
                        emoji=data.get("emoji", data.get("dice", "🎲")),
                        reply_markup=reply_markup,
                        inline_keyboard=inline_keyboard,
                        keyboard=keyboard,
                        disable_notification=disable_notification,
                        reply_to_message_id=reply_to_message_id,
                        message_thread_id=message_thread_id,
                        bot_id=target_bot,
                    )
                # 10. Venue
                elif "venue" in data:
                    venue = data["venue"]
                    await self.api.async_telegram_send_venue(
                        chat_id=target,
                        latitude=float(venue["latitude"]),
                        longitude=float(venue["longitude"]),
                        title=venue["title"],
                        address=venue["address"],
                        foursquare_id=venue.get("foursquare_id"),
                        google_place_id=venue.get("google_place_id"),
                        reply_markup=reply_markup,
                        inline_keyboard=inline_keyboard,
                        keyboard=keyboard,
                        disable_notification=disable_notification,
                        reply_to_message_id=reply_to_message_id,
                        message_thread_id=message_thread_id,
                        bot_id=target_bot,
                    )
                # 11. Contact
                elif "contact" in data:
                    contact = data["contact"]
                    await self.api.async_telegram_send_contact(
                        chat_id=target,
                        phone_number=contact["phone_number"],
                        first_name=contact["first_name"],
                        last_name=contact.get("last_name"),
                        vcard=contact.get("vcard"),
                        reply_markup=reply_markup,
                        inline_keyboard=inline_keyboard,
                        keyboard=keyboard,
                        disable_notification=disable_notification,
                        reply_to_message_id=reply_to_message_id,
                        message_thread_id=message_thread_id,
                        bot_id=target_bot,
                    )
                # 12. Location
                elif "location" in data or ("latitude" in data and "longitude" in data):
                    lat = data.get("latitude") or data.get("location", {}).get(
                        "latitude"
                    )
                    lon = data.get("longitude") or data.get("location", {}).get(
                        "longitude"
                    )
                    await self.api.async_telegram_send_location(
                        chat_id=target,
                        latitude=float(lat),
                        longitude=float(lon),
                        live_period=data.get("live_period"),
                        reply_markup=reply_markup,
                        inline_keyboard=inline_keyboard,
                        disable_notification=disable_notification,
                        reply_to_message_id=reply_to_message_id,
                        message_thread_id=message_thread_id,
                        bot_id=target_bot,
                    )
                # 13. Poll
                elif "poll" in data:
                    poll_cfg = data["poll"]
                    await self.api.async_telegram_send_poll(
                        chat_id=target,
                        question=poll_cfg.get("question", full_text),
                        options=poll_cfg.get("options", []),
                        is_anonymous=poll_cfg.get("is_anonymous", True),
                        poll_type=poll_cfg.get("type", "regular"),
                        allows_multiple_answers=poll_cfg.get(
                            "allows_multiple_answers", False
                        ),
                        correct_option_id=poll_cfg.get("correct_option_id"),
                        explanation=poll_cfg.get("explanation"),
                        category=poll_cfg.get("category", "general"),
                        reply_markup=reply_markup,
                        disable_notification=disable_notification,
                        reply_to_message_id=reply_to_message_id,
                        message_thread_id=message_thread_id,
                        bot_id=target_bot,
                    )
                # 14. Standard Text Message (with optional tag/replace_tag tracking)
                else:
                    cache_key = (str(target), tag) if tag else None
                    existing_msg_id = (
                        self._tag_message_ids.get(cache_key) if cache_key else None
                    )
                    edit_fn = getattr(
                        self.api, "async_telegram_edit_message_text", None
                    )
                    if existing_msg_id and callable(edit_fn):
                        await edit_fn(
                            chat_id=target,
                            message_id=existing_msg_id,
                            text=full_text,
                            parse_mode=parse_mode,
                            reply_markup=reply_markup,
                            bot_id=target_bot,
                        )
                    else:
                        result = await self.api.async_telegram_send_message(
                            chat_id=target,
                            text=full_text,
                            parse_mode=parse_mode,
                            reply_markup=reply_markup,
                            inline_keyboard=inline_keyboard,
                            keyboard=keyboard,
                            disable_notification=disable_notification,
                            reply_to_message_id=reply_to_message_id,
                            message_thread_id=message_thread_id,
                            bot_id=target_bot,
                        )
                        if cache_key and isinstance(result, dict):
                            msg_id = result.get("message_id") or (
                                result.get("result", {}).get("message_id")
                                if isinstance(result.get("result"), dict)
                                else None
                            )
                            if isinstance(msg_id, int):
                                self._tag_message_ids[cache_key] = msg_id
            except Exception as err:
                _LOGGER.error(
                    "Failed to deliver AegisBot notification to %s: %s", target, err
                )
