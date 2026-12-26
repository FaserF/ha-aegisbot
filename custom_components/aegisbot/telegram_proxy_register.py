"""The AegisBot integration."""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, SupportsResponse

from .const import (
    DOMAIN,
)
from .telegram_proxy_chat import build_chat_handlers
from .telegram_proxy_extra import build_extra_handlers
from .telegram_proxy_media import build_media_handlers
from .telegram_proxy_polls import build_poll_handlers

_LOGGER = logging.getLogger(__name__)

EVENT_AUTOMATION_RELOADED = "automation_reloaded"

CORE_PLATFORMS: list[Platform] = [
    Platform.SENSOR,
    Platform.BINARY_SENSOR,
    Platform.SWITCH,
    Platform.BUTTON,
]


def register_telegram_proxy_services(
    hass: HomeAssistant, coordinator: Any, _resolve_target: Any, _resolve_bot: Any
) -> None:
    """Register all 1:1 Telegram-compatible proxy services."""
    _h: dict[str, Any] = {}
    _h.update(build_media_handlers(coordinator, _resolve_target, _resolve_bot))
    _h.update(build_poll_handlers(coordinator, _resolve_target, _resolve_bot))
    _h.update(build_extra_handlers(coordinator, _resolve_target, _resolve_bot))
    _h.update(build_chat_handlers(coordinator, _resolve_target, _resolve_bot))
    handle_send_message = _h["handle_send_message"]
    handle_send_photo = _h["handle_send_photo"]
    handle_send_video = _h["handle_send_video"]
    handle_send_document = _h["handle_send_document"]
    handle_send_animation = _h["handle_send_animation"]
    handle_send_voice = _h["handle_send_voice"]
    handle_send_location = _h["handle_send_location"]
    handle_send_poll = _h["handle_send_poll"]
    handle_stop_poll = _h["handle_stop_poll"]
    handle_edit_message = _h["handle_edit_message"]
    handle_edit_caption = _h["handle_edit_caption"]
    handle_edit_replymarkup = _h["handle_edit_replymarkup"]
    handle_delete_message = _h["handle_delete_message"]
    handle_answer_callback_query = _h["handle_answer_callback_query"]
    handle_send_audio = _h["handle_send_audio"]
    handle_send_sticker = _h["handle_send_sticker"]
    handle_send_chat_action = _h["handle_send_chat_action"]
    handle_send_video_note = _h["handle_send_video_note"]
    handle_send_dice = _h["handle_send_dice"]
    handle_send_venue = _h["handle_send_venue"]
    handle_send_contact = _h["handle_send_contact"]
    handle_edit_message_media = _h["handle_edit_message_media"]
    handle_edit_live_location = _h["handle_edit_live_location"]
    handle_stop_live_location = _h["handle_stop_live_location"]
    handle_set_message_reaction = _h["handle_set_message_reaction"]
    handle_forward_message = _h["handle_forward_message"]
    handle_copy_message = _h["handle_copy_message"]
    handle_pin_message = _h["handle_pin_message"]
    handle_unpin_message = _h["handle_unpin_message"]
    handle_unpin_all_messages = _h["handle_unpin_all_messages"]
    handle_create_forum_topic = _h["handle_create_forum_topic"]
    handle_edit_forum_topic = _h["handle_edit_forum_topic"]
    handle_close_forum_topic = _h["handle_close_forum_topic"]
    handle_reopen_forum_topic = _h["handle_reopen_forum_topic"]
    handle_delete_forum_topic = _h["handle_delete_forum_topic"]
    handle_set_chat_title = _h["handle_set_chat_title"]
    handle_set_chat_description = _h["handle_set_chat_description"]
    handle_leave_chat = _h["handle_leave_chat"]

    hass.services.async_register(
        DOMAIN,
        "send_message",
        handle_send_message,
        supports_response=SupportsResponse.OPTIONAL,
    )
    hass.services.async_register(
        DOMAIN,
        "send_photo",
        handle_send_photo,
        supports_response=SupportsResponse.OPTIONAL,
    )
    hass.services.async_register(DOMAIN, "send_video", handle_send_video)
    hass.services.async_register(DOMAIN, "send_document", handle_send_document)
    hass.services.async_register(DOMAIN, "send_animation", handle_send_animation)
    hass.services.async_register(DOMAIN, "send_voice", handle_send_voice)
    hass.services.async_register(DOMAIN, "send_audio", handle_send_audio)
    hass.services.async_register(DOMAIN, "send_sticker", handle_send_sticker)
    hass.services.async_register(DOMAIN, "send_chat_action", handle_send_chat_action)
    hass.services.async_register(DOMAIN, "send_video_note", handle_send_video_note)
    hass.services.async_register(DOMAIN, "send_dice", handle_send_dice)
    hass.services.async_register(DOMAIN, "send_location", handle_send_location)
    hass.services.async_register(DOMAIN, "send_venue", handle_send_venue)
    hass.services.async_register(DOMAIN, "send_contact", handle_send_contact)
    hass.services.async_register(DOMAIN, "send_poll", handle_send_poll)
    hass.services.async_register(DOMAIN, "stop_poll", handle_stop_poll)
    hass.services.async_register(DOMAIN, "edit_message", handle_edit_message)
    hass.services.async_register(DOMAIN, "edit_caption", handle_edit_caption)
    hass.services.async_register(DOMAIN, "edit_replymarkup", handle_edit_replymarkup)
    hass.services.async_register(
        DOMAIN, "edit_message_media", handle_edit_message_media
    )
    hass.services.async_register(
        DOMAIN, "edit_live_location", handle_edit_live_location
    )
    hass.services.async_register(
        DOMAIN, "stop_live_location", handle_stop_live_location
    )
    hass.services.async_register(
        DOMAIN, "set_message_reaction", handle_set_message_reaction
    )
    hass.services.async_register(DOMAIN, "forward_message", handle_forward_message)
    hass.services.async_register(DOMAIN, "copy_message", handle_copy_message)
    hass.services.async_register(DOMAIN, "pin_message", handle_pin_message)
    hass.services.async_register(DOMAIN, "unpin_message", handle_unpin_message)
    hass.services.async_register(
        DOMAIN, "unpin_all_messages", handle_unpin_all_messages
    )
    hass.services.async_register(
        DOMAIN, "create_forum_topic", handle_create_forum_topic
    )
    hass.services.async_register(DOMAIN, "edit_forum_topic", handle_edit_forum_topic)
    hass.services.async_register(DOMAIN, "close_forum_topic", handle_close_forum_topic)
    hass.services.async_register(
        DOMAIN, "reopen_forum_topic", handle_reopen_forum_topic
    )
    hass.services.async_register(
        DOMAIN, "delete_forum_topic", handle_delete_forum_topic
    )
    hass.services.async_register(DOMAIN, "set_chat_title", handle_set_chat_title)
    hass.services.async_register(
        DOMAIN, "set_chat_description", handle_set_chat_description
    )
    hass.services.async_register(DOMAIN, "delete_message", handle_delete_message)
    hass.services.async_register(
        DOMAIN, "answer_callback_query", handle_answer_callback_query
    )
    hass.services.async_register(DOMAIN, "leave_chat", handle_leave_chat)
