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


def build_poll_handlers(
    coordinator: Any, _resolve_target: Any, _resolve_bot: Any
) -> dict[str, Any]:
    """Create Telegram proxy service handlers."""

    async def handle_send_poll(call: ServiceCall) -> None:
        """Handle send_poll (smart polls for meetings, votes, food, etc.)."""
        targets = _resolve_target(call)
        question = call.data["question"]
        options = call.data["options"]
        is_anonymous = call.data.get("is_anonymous", True)
        poll_type = call.data.get("type", "regular")
        allows_multiple_answers = call.data.get("allows_multiple_answers", False)
        correct_option_id = call.data.get("correct_option_id")
        explanation = call.data.get("explanation")
        category = call.data.get("category", "general")
        reply_markup = call.data.get("reply_markup")
        disable_notification = call.data.get("disable_notification", False)
        reply_to_message_id = call.data.get("reply_to_message_id")
        message_thread_id = call.data.get("message_thread_id")
        bot = _resolve_bot(call)

        for t in targets:
            await coordinator.api.async_telegram_send_poll(
                chat_id=t,
                question=question,
                options=options,
                is_anonymous=is_anonymous,
                poll_type=poll_type,
                allows_multiple_answers=allows_multiple_answers,
                correct_option_id=correct_option_id,
                explanation=explanation,
                category=category,
                reply_markup=reply_markup,
                disable_notification=disable_notification,
                reply_to_message_id=reply_to_message_id,
                message_thread_id=message_thread_id,
                bot_id=bot,
            )

    async def handle_stop_poll(call: ServiceCall) -> None:
        """Handle stop_poll service call."""
        targets = _resolve_target(call)
        message_id = call.data["message_id"]
        reply_markup = call.data.get("reply_markup")
        bot = _resolve_bot(call)
        for t in targets:
            await coordinator.api.async_telegram_stop_poll(
                chat_id=t,
                message_id=message_id,
                reply_markup=reply_markup,
                bot_id=bot,
            )

    async def handle_edit_message(call: ServiceCall) -> None:
        """Handle edit_message / edit_message_text service call."""
        targets = _resolve_target(call)
        message_id = call.data["message_id"]
        text = call.data.get("message") or call.data.get("text", "")
        parse_mode = call.data.get("parse_mode", "HTML")
        inline_keyboard = call.data.get("inline_keyboard")
        reply_markup = call.data.get("reply_markup")
        bot = _resolve_bot(call)

        for t in targets:
            await coordinator.api.async_telegram_edit_message_text(
                chat_id=t,
                message_id=message_id,
                text=text,
                parse_mode=parse_mode,
                reply_markup=reply_markup,
                inline_keyboard=inline_keyboard,
                bot_id=bot,
            )

    async def handle_edit_caption(call: ServiceCall) -> None:
        """Handle edit_caption service call."""
        targets = _resolve_target(call)
        message_id = call.data["message_id"]
        caption = call.data["caption"]
        parse_mode = call.data.get("parse_mode", "HTML")
        inline_keyboard = call.data.get("inline_keyboard")
        reply_markup = call.data.get("reply_markup")
        bot = _resolve_bot(call)

        for t in targets:
            await coordinator.api.async_telegram_edit_message_caption(
                chat_id=t,
                message_id=message_id,
                caption=caption,
                parse_mode=parse_mode,
                reply_markup=reply_markup,
                inline_keyboard=inline_keyboard,
                bot_id=bot,
            )

    async def handle_edit_replymarkup(call: ServiceCall) -> None:
        """Handle edit_replymarkup service call."""
        targets = _resolve_target(call)
        message_id = call.data["message_id"]
        inline_keyboard = call.data.get("inline_keyboard")
        reply_markup = call.data.get("reply_markup")
        bot = _resolve_bot(call)

        for t in targets:
            await coordinator.api.async_telegram_edit_message_reply_markup(
                chat_id=t,
                message_id=message_id,
                reply_markup=reply_markup,
                inline_keyboard=inline_keyboard,
                bot_id=bot,
            )

    async def handle_delete_message(call: ServiceCall) -> None:
        """Handle delete_message service call."""
        targets = _resolve_target(call)
        message_id = call.data["message_id"]
        bot = _resolve_bot(call)
        for t in targets:
            await coordinator.api.async_telegram_delete_message(
                chat_id=t, message_id=message_id, bot_id=bot
            )

    async def handle_answer_callback_query(call: ServiceCall) -> None:
        """Handle answer_callback_query service call."""
        cb_id = call.data["callback_query_id"]
        text = call.data.get("message") or call.data.get("text")
        show_alert = call.data.get("show_alert", False)
        url = call.data.get("url")
        cache_time = call.data.get("cache_time")
        bot = _resolve_bot(call)
        await coordinator.api.async_telegram_answer_callback_query(
            callback_query_id=cb_id,
            text=text,
            show_alert=show_alert,
            url=url,
            cache_time=cache_time,
            bot_id=bot,
        )

    return {
        "handle_send_poll": handle_send_poll,
        "handle_stop_poll": handle_stop_poll,
        "handle_edit_message": handle_edit_message,
        "handle_edit_caption": handle_edit_caption,
        "handle_edit_replymarkup": handle_edit_replymarkup,
        "handle_delete_message": handle_delete_message,
        "handle_answer_callback_query": handle_answer_callback_query,
    }
