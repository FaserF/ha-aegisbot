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
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.typing import ConfigType, DiscoveryInfoType

from .const import CONF_ALLOWED_CHAT_IDS, CONF_DEFAULT_BOT_ID, DOMAIN
from .coordinator import AegisBotDataCoordinator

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
    coordinator: AegisBotDataCoordinator = hass.data[DOMAIN].get(entry_id)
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
    entry: ConfigEntry,
    async_add_entities: Any,
) -> None:
    """Set up the notify entity platform for AegisBot."""
    from homeassistant.components.notify import NotifyEntity
    from homeassistant.helpers.device_registry import DeviceInfo

    coordinator: AegisBotDataCoordinator = hass.data[DOMAIN][entry.entry_id]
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
        """Entity exposing AegisBot notifications."""

        _attr_has_entity_name = True
        _attr_name = "Notifications"
        _attr_unique_id = f"{entry.entry_id}_notify"
        _attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="AegisBot System",
            manufacturer="AegisBot",
        )

        async def async_send_message(
            self, message: str, title: str | None = None
        ) -> None:
            """Send a notification message through AegisBot."""
            await service.async_send_message(message=message, title=title)

    async_add_entities([_AegisBotNotifyEntity()])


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

        # Bot routing (specific bot selection or default bot fallback)
        target_bot = data.get("bot") or data.get("bot_id") or self.default_bot_id

        # Merge title and message if title present
        full_text = f"<b>{title}</b>\n{message}" if title else message

        parse_mode = data.get("parse_mode", "HTML")
        inline_keyboard = data.get("inline_keyboard")
        keyboard = data.get("keyboard")
        reply_markup = data.get("reply_markup")
        disable_notification = data.get("disable_notification", False)
        reply_to_message_id = data.get("reply_to_message_id")
        message_thread_id = data.get("message_thread_id")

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
                # 14. Standard Text Message
                else:
                    await self.api.async_telegram_send_message(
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
            except Exception as err:
                _LOGGER.error(
                    "Failed to deliver AegisBot notification to %s: %s", target, err
                )
