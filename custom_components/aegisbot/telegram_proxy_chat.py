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


def build_chat_handlers(
    coordinator: Any, _resolve_target: Any, _resolve_bot: Any
) -> dict[str, Any]:
    """Create Telegram proxy service handlers."""

    async def handle_forward_message(call: ServiceCall) -> None:
        """Handle forward_message service call."""
        targets = _resolve_target(call)
        from_chat_id = call.data["from_chat_id"]
        message_id = call.data["message_id"]
        disable_notification = call.data.get("disable_notification", False)
        message_thread_id = call.data.get("message_thread_id")
        bot = _resolve_bot(call)

        for t in targets:
            await coordinator.api.async_telegram_forward_message(
                chat_id=t,
                from_chat_id=from_chat_id,
                message_id=message_id,
                disable_notification=disable_notification,
                message_thread_id=message_thread_id,
                bot_id=bot,
            )

    async def handle_copy_message(call: ServiceCall) -> None:
        """Handle copy_message service call."""
        targets = _resolve_target(call)
        from_chat_id = call.data["from_chat_id"]
        message_id = call.data["message_id"]
        caption = call.data.get("caption") or call.data.get("message")
        parse_mode = call.data.get("parse_mode", "HTML")
        inline_keyboard = call.data.get("inline_keyboard")
        keyboard = call.data.get("keyboard")
        reply_markup = call.data.get("reply_markup")
        disable_notification = call.data.get("disable_notification", False)
        message_thread_id = call.data.get("message_thread_id")
        bot = _resolve_bot(call)

        for t in targets:
            await coordinator.api.async_telegram_copy_message(
                chat_id=t,
                from_chat_id=from_chat_id,
                message_id=message_id,
                caption=caption,
                parse_mode=parse_mode,
                reply_markup=reply_markup,
                inline_keyboard=inline_keyboard,
                keyboard=keyboard,
                disable_notification=disable_notification,
                message_thread_id=message_thread_id,
                bot_id=bot,
            )

    async def handle_pin_message(call: ServiceCall) -> None:
        """Handle pin_message service call."""
        targets = _resolve_target(call)
        message_id = call.data["message_id"]
        disable_notification = call.data.get("disable_notification", False)
        bot = _resolve_bot(call)

        for t in targets:
            await coordinator.api.async_telegram_pin_message(
                chat_id=t,
                message_id=message_id,
                disable_notification=disable_notification,
                bot_id=bot,
            )

    async def handle_unpin_message(call: ServiceCall) -> None:
        """Handle unpin_message service call."""
        targets = _resolve_target(call)
        message_id = call.data.get("message_id")
        bot = _resolve_bot(call)

        for t in targets:
            await coordinator.api.async_telegram_unpin_message(
                chat_id=t, message_id=message_id, bot_id=bot
            )

    async def handle_unpin_all_messages(call: ServiceCall) -> None:
        """Handle unpin_all_messages service call."""
        targets = _resolve_target(call)
        bot = _resolve_bot(call)

        for t in targets:
            await coordinator.api.async_telegram_unpin_all_messages(
                chat_id=t, bot_id=bot
            )

    async def handle_create_forum_topic(call: ServiceCall) -> None:
        """Handle create_forum_topic service call."""
        targets = _resolve_target(call)
        name = call.data["name"]
        icon_color = call.data.get("icon_color")
        icon_custom_emoji_id = call.data.get("icon_custom_emoji_id")
        bot = _resolve_bot(call)

        for t in targets:
            await coordinator.api.async_telegram_create_forum_topic(
                chat_id=t,
                name=name,
                icon_color=icon_color,
                icon_custom_emoji_id=icon_custom_emoji_id,
                bot_id=bot,
            )

    async def handle_edit_forum_topic(call: ServiceCall) -> None:
        """Handle edit_forum_topic service call."""
        targets = _resolve_target(call)
        message_thread_id = call.data["message_thread_id"]
        name = call.data.get("name")
        icon_custom_emoji_id = call.data.get("icon_custom_emoji_id")
        bot = _resolve_bot(call)

        for t in targets:
            await coordinator.api.async_telegram_edit_forum_topic(
                chat_id=t,
                message_thread_id=message_thread_id,
                name=name,
                icon_custom_emoji_id=icon_custom_emoji_id,
                bot_id=bot,
            )

    async def handle_close_forum_topic(call: ServiceCall) -> None:
        """Handle close_forum_topic service call."""
        targets = _resolve_target(call)
        message_thread_id = call.data["message_thread_id"]
        bot = _resolve_bot(call)

        for t in targets:
            await coordinator.api.async_telegram_close_forum_topic(
                chat_id=t, message_thread_id=message_thread_id, bot_id=bot
            )

    async def handle_reopen_forum_topic(call: ServiceCall) -> None:
        """Handle reopen_forum_topic service call."""
        targets = _resolve_target(call)
        message_thread_id = call.data["message_thread_id"]
        bot = _resolve_bot(call)

        for t in targets:
            await coordinator.api.async_telegram_reopen_forum_topic(
                chat_id=t, message_thread_id=message_thread_id, bot_id=bot
            )

    async def handle_delete_forum_topic(call: ServiceCall) -> None:
        """Handle delete_forum_topic service call."""
        targets = _resolve_target(call)
        message_thread_id = call.data["message_thread_id"]
        bot = _resolve_bot(call)

        for t in targets:
            await coordinator.api.async_telegram_delete_forum_topic(
                chat_id=t, message_thread_id=message_thread_id, bot_id=bot
            )

    async def handle_set_chat_title(call: ServiceCall) -> None:
        """Handle set_chat_title service call."""
        targets = _resolve_target(call)
        title = call.data["title"]
        bot = _resolve_bot(call)

        for t in targets:
            await coordinator.api.async_telegram_set_chat_title(
                chat_id=t, title=title, bot_id=bot
            )

    async def handle_set_chat_description(call: ServiceCall) -> None:
        """Handle set_chat_description service call."""
        targets = _resolve_target(call)
        description = call.data["description"]
        bot = _resolve_bot(call)

        for t in targets:
            await coordinator.api.async_telegram_set_chat_description(
                chat_id=t, description=description, bot_id=bot
            )

    async def handle_leave_chat(call: ServiceCall) -> None:
        """Handle leave_chat service call."""
        targets = _resolve_target(call)
        bot = _resolve_bot(call)
        for t in targets:
            await coordinator.api.async_telegram_leave_chat(chat_id=t, bot_id=bot)

    return {
        "handle_forward_message": handle_forward_message,
        "handle_copy_message": handle_copy_message,
        "handle_pin_message": handle_pin_message,
        "handle_unpin_message": handle_unpin_message,
        "handle_unpin_all_messages": handle_unpin_all_messages,
        "handle_create_forum_topic": handle_create_forum_topic,
        "handle_edit_forum_topic": handle_edit_forum_topic,
        "handle_close_forum_topic": handle_close_forum_topic,
        "handle_reopen_forum_topic": handle_reopen_forum_topic,
        "handle_delete_forum_topic": handle_delete_forum_topic,
        "handle_set_chat_title": handle_set_chat_title,
        "handle_set_chat_description": handle_set_chat_description,
        "handle_leave_chat": handle_leave_chat,
    }
