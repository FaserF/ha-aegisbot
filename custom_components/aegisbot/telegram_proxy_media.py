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


def build_media_handlers(coordinator: Any, _resolve_target: Any, _resolve_bot: Any) -> dict[str, Any]:
    """Create Telegram proxy service handlers."""


    async def handle_send_message(call: ServiceCall) -> None:
        """Handle send_message (1:1 Telegram compatible)."""
        targets = _resolve_target(call)
        text = call.data.get("message") or call.data.get("text", "")
        title = call.data.get("title")
        if title:
            text = f"<b>{title}</b>\n{text}"

        data = call.data.get("data") or {}
        parse_mode = call.data.get("parse_mode") or data.get("parse_mode", "HTML")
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
            await coordinator.api.async_telegram_send_message(
                chat_id=t,
                text=text,
                parse_mode=parse_mode,
                reply_markup=reply_markup,
                inline_keyboard=inline_keyboard,
                keyboard=keyboard,
                disable_notification=disable_notification,
                reply_to_message_id=reply_to_message_id,
                message_thread_id=message_thread_id,
                bot_id=bot,
            )

    async def handle_send_photo(call: ServiceCall) -> None:
        """Handle send_photo (1:1 Telegram compatible)."""
        targets = _resolve_target(call)
        file_path = (
            call.data.get("file") or call.data.get("url") or call.data.get("photo")
        )
        caption = (
            call.data.get("caption")
            or call.data.get("message")
            or call.data.get("text")
        )
        data = call.data.get("data") or {}
        parse_mode = call.data.get("parse_mode") or data.get("parse_mode", "HTML")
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
            await coordinator.api.async_telegram_send_photo(
                chat_id=t,
                file=file_path,
                caption=caption,
                parse_mode=parse_mode,
                reply_markup=reply_markup,
                inline_keyboard=inline_keyboard,
                keyboard=keyboard,
                disable_notification=disable_notification,
                reply_to_message_id=reply_to_message_id,
                message_thread_id=message_thread_id,
                bot_id=bot,
            )

    async def handle_send_video(call: ServiceCall) -> None:
        """Handle send_video (1:1 Telegram compatible)."""
        targets = _resolve_target(call)
        file_path = (
            call.data.get("file") or call.data.get("video") or call.data.get("url")
        )
        caption = (
            call.data.get("caption")
            or call.data.get("message")
            or call.data.get("text")
        )
        data = call.data.get("data") or {}
        parse_mode = call.data.get("parse_mode") or data.get("parse_mode", "HTML")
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
            await coordinator.api.async_telegram_send_video(
                chat_id=t,
                file=file_path,
                caption=caption,
                parse_mode=parse_mode,
                reply_markup=reply_markup,
                inline_keyboard=inline_keyboard,
                keyboard=keyboard,
                disable_notification=disable_notification,
                reply_to_message_id=reply_to_message_id,
                message_thread_id=message_thread_id,
                bot_id=bot,
            )

    async def handle_send_document(call: ServiceCall) -> None:
        """Handle send_document (1:1 Telegram compatible)."""
        targets = _resolve_target(call)
        file_path = (
            call.data.get("file")
            or call.data.get("document")
            or call.data.get("url")
        )
        caption = (
            call.data.get("caption")
            or call.data.get("message")
            or call.data.get("text")
        )
        data = call.data.get("data") or {}
        parse_mode = call.data.get("parse_mode") or data.get("parse_mode", "HTML")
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
            await coordinator.api.async_telegram_send_document(
                chat_id=t,
                file=file_path,
                caption=caption,
                parse_mode=parse_mode,
                reply_markup=reply_markup,
                inline_keyboard=inline_keyboard,
                keyboard=keyboard,
                disable_notification=disable_notification,
                reply_to_message_id=reply_to_message_id,
                message_thread_id=message_thread_id,
                bot_id=bot,
            )

    async def handle_send_animation(call: ServiceCall) -> None:
        """Handle send_animation (1:1 Telegram compatible)."""
        targets = _resolve_target(call)
        file_path = (
            call.data.get("file")
            or call.data.get("animation")
            or call.data.get("url")
        )
        caption = (
            call.data.get("caption")
            or call.data.get("message")
            or call.data.get("text")
        )
        data = call.data.get("data") or {}
        parse_mode = call.data.get("parse_mode") or data.get("parse_mode", "HTML")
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
            await coordinator.api.async_telegram_send_animation(
                chat_id=t,
                file=file_path,
                caption=caption,
                parse_mode=parse_mode,
                reply_markup=reply_markup,
                inline_keyboard=inline_keyboard,
                keyboard=keyboard,
                disable_notification=disable_notification,
                reply_to_message_id=reply_to_message_id,
                message_thread_id=message_thread_id,
                bot_id=bot,
            )

    async def handle_send_voice(call: ServiceCall) -> None:
        """Handle send_voice (1:1 Telegram compatible)."""
        targets = _resolve_target(call)
        file_path = (
            call.data.get("file") or call.data.get("voice") or call.data.get("url")
        )
        caption = (
            call.data.get("caption")
            or call.data.get("message")
            or call.data.get("text")
        )
        data = call.data.get("data") or {}
        parse_mode = call.data.get("parse_mode") or data.get("parse_mode", "HTML")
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
            await coordinator.api.async_telegram_send_voice(
                chat_id=t,
                file=file_path,
                caption=caption,
                parse_mode=parse_mode,
                reply_markup=reply_markup,
                inline_keyboard=inline_keyboard,
                keyboard=keyboard,
                disable_notification=disable_notification,
                reply_to_message_id=reply_to_message_id,
                message_thread_id=message_thread_id,
                bot_id=bot,
            )

    async def handle_send_location(call: ServiceCall) -> None:
        """Handle send_location (1:1 Telegram compatible)."""
        targets = _resolve_target(call)
        lat = call.data["latitude"]
        lon = call.data["longitude"]
        live_period = call.data.get("live_period")
        inline_keyboard = call.data.get("inline_keyboard")
        reply_markup = call.data.get("reply_markup")
        disable_notification = call.data.get("disable_notification", False)
        reply_to_message_id = call.data.get("reply_to_message_id")
        message_thread_id = call.data.get("message_thread_id")
        bot = _resolve_bot(call)

        for t in targets:
            await coordinator.api.async_telegram_send_location(
                chat_id=t,
                latitude=float(lat),
                longitude=float(lon),
                live_period=live_period,
                reply_markup=reply_markup,
                inline_keyboard=inline_keyboard,
                disable_notification=disable_notification,
                reply_to_message_id=reply_to_message_id,
                message_thread_id=message_thread_id,
                bot_id=bot,
            )


    return {
        "handle_send_message": handle_send_message,
        "handle_send_photo": handle_send_photo,
        "handle_send_video": handle_send_video,
        "handle_send_document": handle_send_document,
        "handle_send_animation": handle_send_animation,
        "handle_send_voice": handle_send_voice,
        "handle_send_location": handle_send_location,
    }
