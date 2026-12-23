"""The AegisBot integration."""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.const import Platform
from homeassistant.core import ServiceCall

_LOGGER = logging.getLogger(__name__)

EVENT_AUTOMATION_RELOADED = "automation_reloaded"

CORE_PLATFORMS: list[Platform] = [
    Platform.SENSOR,
    Platform.BINARY_SENSOR,
    Platform.SWITCH,
    Platform.BUTTON,
]


def build_extra_handlers(coordinator: Any, _resolve_target: Any, _resolve_bot: Any) -> dict[str, Any]:
    """Create Telegram proxy service handlers."""

    async def handle_send_audio(call: ServiceCall) -> None:
        """Handle send_audio service call."""
        targets = _resolve_target(call)
        audio = (
            call.data.get("file") or call.data.get("url") or call.data.get("audio")
        )
        caption = (
            call.data.get("caption")
            or call.data.get("message")
            or call.data.get("text")
        )
        data = call.data.get("data") or {}
        parse_mode = call.data.get("parse_mode") or data.get("parse_mode", "HTML")
        duration = call.data.get("duration") or data.get("duration")
        performer = call.data.get("performer") or data.get("performer")
        title = call.data.get("title") or data.get("title")
        inline_keyboard = call.data.get("inline_keyboard") or data.get(
            "inline_keyboard"
        )
        keyboard = call.data.get("keyboard") or data.get("keyboard")
        reply_markup = call.data.get("reply_markup") or data.get("reply_markup")
        disable_notification = call.data.get(
            "disable_notification", data.get("disable_notification", False)
        )
        reply_to_message_id = call.data.get("reply_to_message_id") or data.get(
            "reply_to_message_id"
        )
        message_thread_id = call.data.get("message_thread_id") or data.get(
            "message_thread_id"
        )
        bot = _resolve_bot(call)

        for t in targets:
            await coordinator.api.async_telegram_send_audio(
                chat_id=t,
                audio=audio,
                caption=caption,
                parse_mode=parse_mode,
                duration=duration,
                performer=performer,
                title=title,
                reply_markup=reply_markup,
                inline_keyboard=inline_keyboard,
                keyboard=keyboard,
                disable_notification=disable_notification,
                reply_to_message_id=reply_to_message_id,
                message_thread_id=message_thread_id,
                bot_id=bot,
            )

    async def handle_send_sticker(call: ServiceCall) -> None:
        """Handle send_sticker service call."""
        targets = _resolve_target(call)
        sticker = (
            call.data.get("file")
            or call.data.get("url")
            or call.data.get("sticker")
        )
        data = call.data.get("data") or {}
        inline_keyboard = call.data.get("inline_keyboard") or data.get(
            "inline_keyboard"
        )
        keyboard = call.data.get("keyboard") or data.get("keyboard")
        reply_markup = call.data.get("reply_markup") or data.get("reply_markup")
        disable_notification = call.data.get(
            "disable_notification", data.get("disable_notification", False)
        )
        reply_to_message_id = call.data.get("reply_to_message_id") or data.get(
            "reply_to_message_id"
        )
        message_thread_id = call.data.get("message_thread_id") or data.get(
            "message_thread_id"
        )
        bot = _resolve_bot(call)

        for t in targets:
            await coordinator.api.async_telegram_send_sticker(
                chat_id=t,
                sticker=sticker,
                reply_markup=reply_markup,
                inline_keyboard=inline_keyboard,
                keyboard=keyboard,
                disable_notification=disable_notification,
                reply_to_message_id=reply_to_message_id,
                message_thread_id=message_thread_id,
                bot_id=bot,
            )

    async def handle_send_chat_action(call: ServiceCall) -> None:
        """Handle send_chat_action / send_action service call."""
        targets = _resolve_target(call)
        action = call.data.get("action", "typing")
        data = call.data.get("data") or {}
        message_thread_id = call.data.get("message_thread_id") or data.get(
            "message_thread_id"
        )
        bot = _resolve_bot(call)

        for t in targets:
            await coordinator.api.async_telegram_send_chat_action(
                chat_id=t,
                action=action,
                message_thread_id=message_thread_id,
                bot_id=bot,
            )

    async def handle_send_video_note(call: ServiceCall) -> None:
        """Handle send_video_note service call."""
        targets = _resolve_target(call)
        video_note = (
            call.data.get("file")
            or call.data.get("url")
            or call.data.get("video_note")
        )
        data = call.data.get("data") or {}
        duration = call.data.get("duration") or data.get("duration")
        length = call.data.get("length") or data.get("length")
        inline_keyboard = call.data.get("inline_keyboard") or data.get(
            "inline_keyboard"
        )
        keyboard = call.data.get("keyboard") or data.get("keyboard")
        reply_markup = call.data.get("reply_markup") or data.get("reply_markup")
        disable_notification = call.data.get(
            "disable_notification", data.get("disable_notification", False)
        )
        reply_to_message_id = call.data.get("reply_to_message_id") or data.get(
            "reply_to_message_id"
        )
        message_thread_id = call.data.get("message_thread_id") or data.get(
            "message_thread_id"
        )
        bot = _resolve_bot(call)

        for t in targets:
            await coordinator.api.async_telegram_send_video_note(
                chat_id=t,
                video_note=video_note,
                duration=duration,
                length=length,
                reply_markup=reply_markup,
                inline_keyboard=inline_keyboard,
                keyboard=keyboard,
                disable_notification=disable_notification,
                reply_to_message_id=reply_to_message_id,
                message_thread_id=message_thread_id,
                bot_id=bot,
            )

    async def handle_send_dice(call: ServiceCall) -> None:
        """Handle send_dice service call."""
        targets = _resolve_target(call)
        emoji = call.data.get("emoji", "🎲")
        data = call.data.get("data") or {}
        inline_keyboard = call.data.get("inline_keyboard") or data.get(
            "inline_keyboard"
        )
        keyboard = call.data.get("keyboard") or data.get("keyboard")
        reply_markup = call.data.get("reply_markup") or data.get("reply_markup")
        disable_notification = call.data.get(
            "disable_notification", data.get("disable_notification", False)
        )
        reply_to_message_id = call.data.get("reply_to_message_id") or data.get(
            "reply_to_message_id"
        )
        message_thread_id = call.data.get("message_thread_id") or data.get(
            "message_thread_id"
        )
        bot = _resolve_bot(call)

        for t in targets:
            await coordinator.api.async_telegram_send_dice(
                chat_id=t,
                emoji=emoji,
                reply_markup=reply_markup,
                inline_keyboard=inline_keyboard,
                keyboard=keyboard,
                disable_notification=disable_notification,
                reply_to_message_id=reply_to_message_id,
                message_thread_id=message_thread_id,
                bot_id=bot,
            )

    async def handle_send_venue(call: ServiceCall) -> None:
        """Handle send_venue service call."""
        targets = _resolve_target(call)
        latitude = float(call.data["latitude"])
        longitude = float(call.data["longitude"])
        title = call.data["title"]
        address = call.data["address"]
        foursquare_id = call.data.get("foursquare_id")
        google_place_id = call.data.get("google_place_id")
        data = call.data.get("data") or {}
        inline_keyboard = call.data.get("inline_keyboard") or data.get(
            "inline_keyboard"
        )
        keyboard = call.data.get("keyboard") or data.get("keyboard")
        reply_markup = call.data.get("reply_markup") or data.get("reply_markup")
        disable_notification = call.data.get(
            "disable_notification", data.get("disable_notification", False)
        )
        reply_to_message_id = call.data.get("reply_to_message_id") or data.get(
            "reply_to_message_id"
        )
        message_thread_id = call.data.get("message_thread_id") or data.get(
            "message_thread_id"
        )
        bot = _resolve_bot(call)

        for t in targets:
            await coordinator.api.async_telegram_send_venue(
                chat_id=t,
                latitude=latitude,
                longitude=longitude,
                title=title,
                address=address,
                foursquare_id=foursquare_id,
                google_place_id=google_place_id,
                reply_markup=reply_markup,
                inline_keyboard=inline_keyboard,
                keyboard=keyboard,
                disable_notification=disable_notification,
                reply_to_message_id=reply_to_message_id,
                message_thread_id=message_thread_id,
                bot_id=bot,
            )

    async def handle_send_contact(call: ServiceCall) -> None:
        """Handle send_contact service call."""
        targets = _resolve_target(call)
        phone_number = call.data["phone_number"]
        first_name = call.data["first_name"]
        last_name = call.data.get("last_name")
        vcard = call.data.get("vcard")
        data = call.data.get("data") or {}
        inline_keyboard = call.data.get("inline_keyboard") or data.get(
            "inline_keyboard"
        )
        keyboard = call.data.get("keyboard") or data.get("keyboard")
        reply_markup = call.data.get("reply_markup") or data.get("reply_markup")
        disable_notification = call.data.get(
            "disable_notification", data.get("disable_notification", False)
        )
        reply_to_message_id = call.data.get("reply_to_message_id") or data.get(
            "reply_to_message_id"
        )
        message_thread_id = call.data.get("message_thread_id") or data.get(
            "message_thread_id"
        )
        bot = _resolve_bot(call)

        for t in targets:
            await coordinator.api.async_telegram_send_contact(
                chat_id=t,
                phone_number=phone_number,
                first_name=first_name,
                last_name=last_name,
                vcard=vcard,
                reply_markup=reply_markup,
                inline_keyboard=inline_keyboard,
                keyboard=keyboard,
                disable_notification=disable_notification,
                reply_to_message_id=reply_to_message_id,
                message_thread_id=message_thread_id,
                bot_id=bot,
            )

    async def handle_edit_message_media(call: ServiceCall) -> None:
        """Handle edit_message_media service call."""
        targets = _resolve_target(call)
        message_id = call.data["message_id"]
        media = (
            call.data.get("file") or call.data.get("url") or call.data.get("media")
        )
        media_type = call.data.get("media_type", "photo")
        caption = call.data.get("caption") or call.data.get("message")
        parse_mode = call.data.get("parse_mode", "HTML")
        inline_keyboard = call.data.get("inline_keyboard")
        reply_markup = call.data.get("reply_markup")
        bot = _resolve_bot(call)

        for t in targets:
            await coordinator.api.async_telegram_edit_message_media(
                chat_id=t,
                message_id=message_id,
                media=media,
                media_type=media_type,
                caption=caption,
                parse_mode=parse_mode,
                reply_markup=reply_markup,
                inline_keyboard=inline_keyboard,
                bot_id=bot,
            )

    async def handle_edit_live_location(call: ServiceCall) -> None:
        """Handle edit_live_location service call."""
        targets = _resolve_target(call)
        message_id = call.data["message_id"]
        latitude = float(call.data["latitude"])
        longitude = float(call.data["longitude"])
        inline_keyboard = call.data.get("inline_keyboard")
        reply_markup = call.data.get("reply_markup")
        bot = _resolve_bot(call)

        for t in targets:
            await coordinator.api.async_telegram_edit_live_location(
                chat_id=t,
                message_id=message_id,
                latitude=latitude,
                longitude=longitude,
                reply_markup=reply_markup,
                inline_keyboard=inline_keyboard,
                bot_id=bot,
            )

    async def handle_stop_live_location(call: ServiceCall) -> None:
        """Handle stop_live_location service call."""
        targets = _resolve_target(call)
        message_id = call.data["message_id"]
        inline_keyboard = call.data.get("inline_keyboard")
        reply_markup = call.data.get("reply_markup")
        bot = _resolve_bot(call)

        for t in targets:
            await coordinator.api.async_telegram_stop_live_location(
                chat_id=t,
                message_id=message_id,
                reply_markup=reply_markup,
                inline_keyboard=inline_keyboard,
                bot_id=bot,
            )

    async def handle_set_message_reaction(call: ServiceCall) -> None:
        """Handle set_message_reaction service call."""
        targets = _resolve_target(call)
        message_id = call.data["message_id"]
        reaction = call.data.get("reaction", "👍")
        is_big = call.data.get("is_big", False)
        bot = _resolve_bot(call)

        for t in targets:
            await coordinator.api.async_telegram_set_message_reaction(
                chat_id=t,
                message_id=message_id,
                reaction=reaction,
                is_big=is_big,
                bot_id=bot,
            )


    return {
        "handle_send_audio": handle_send_audio,
        "handle_send_sticker": handle_send_sticker,
        "handle_send_chat_action": handle_send_chat_action,
        "handle_send_video_note": handle_send_video_note,
        "handle_send_dice": handle_send_dice,
        "handle_send_venue": handle_send_venue,
        "handle_send_contact": handle_send_contact,
        "handle_edit_message_media": handle_edit_message_media,
        "handle_edit_live_location": handle_edit_live_location,
        "handle_stop_live_location": handle_stop_live_location,
        "handle_set_message_reaction": handle_set_message_reaction,
    }
