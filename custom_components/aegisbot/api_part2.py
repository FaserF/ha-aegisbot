"""Extracted methods (part 2) for AegisBotApiClient."""

from __future__ import annotations

from typing import Any

try:
    from asyncio import timeout as asyncio_timeout
except ImportError:
    pass  # type: ignore[no-redef]


class _AegisBotApiClientPart2Mixin:
    """Mixin part 2 for AegisBotApiClient."""

    async def async_telegram_send_sticker(
        self,
        chat_id: int | str,
        sticker: Any,
        reply_markup: Any = None,
        inline_keyboard: Any = None,
        keyboard: Any = None,
        disable_notification: bool = False,
        reply_to_message_id: int | None = None,
        message_thread_id: int | None = None,
        bot_id: int | str | None = None,
    ) -> dict[str, Any]:
        """Send sticker via Telegram."""
        payload: dict[str, Any] = {
            "chat_id": chat_id,
            "sticker": sticker,
            "disable_notification": disable_notification,
        }
        if reply_markup is not None:
            payload["reply_markup"] = reply_markup
        if inline_keyboard is not None:
            payload["inline_keyboard"] = inline_keyboard
        if keyboard is not None:
            payload["keyboard"] = keyboard
        if reply_to_message_id is not None:
            payload["reply_to_message_id"] = reply_to_message_id
        if message_thread_id is not None:
            payload["message_thread_id"] = message_thread_id
        if bot_id is not None:
            payload["bot_id"] = bot_id

        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/telegram/send_sticker",
            data=payload,
        )

    async def async_telegram_send_chat_action(
        self,
        chat_id: int | str,
        action: str = "typing",
        message_thread_id: int | None = None,
        bot_id: int | str | None = None,
    ) -> dict[str, Any]:
        """Send chat action indicator."""
        payload: dict[str, Any] = {
            "chat_id": chat_id,
            "action": action,
        }
        if message_thread_id is not None:
            payload["message_thread_id"] = message_thread_id
        if bot_id is not None:
            payload["bot_id"] = bot_id

        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/telegram/send_chat_action",
            data=payload,
        )

    async def async_telegram_send_video_note(
        self,
        chat_id: int | str,
        video_note: Any,
        duration: int | None = None,
        length: int | None = None,
        reply_markup: Any = None,
        inline_keyboard: Any = None,
        keyboard: Any = None,
        disable_notification: bool = False,
        reply_to_message_id: int | None = None,
        message_thread_id: int | None = None,
        bot_id: int | str | None = None,
    ) -> dict[str, Any]:
        """Send circular video note (Telescope)."""
        payload: dict[str, Any] = {
            "chat_id": chat_id,
            "video_note": video_note,
            "disable_notification": disable_notification,
        }
        if duration is not None:
            payload["duration"] = duration
        if length is not None:
            payload["length"] = length
        if reply_markup is not None:
            payload["reply_markup"] = reply_markup
        if inline_keyboard is not None:
            payload["inline_keyboard"] = inline_keyboard
        if keyboard is not None:
            payload["keyboard"] = keyboard
        if reply_to_message_id is not None:
            payload["reply_to_message_id"] = reply_to_message_id
        if message_thread_id is not None:
            payload["message_thread_id"] = message_thread_id
        if bot_id is not None:
            payload["bot_id"] = bot_id

        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/telegram/send_video_note",
            data=payload,
        )

    async def async_telegram_send_dice(
        self,
        chat_id: int | str,
        emoji: str = "🎲",
        reply_markup: Any = None,
        inline_keyboard: Any = None,
        keyboard: Any = None,
        disable_notification: bool = False,
        reply_to_message_id: int | None = None,
        message_thread_id: int | None = None,
        bot_id: int | str | None = None,
    ) -> dict[str, Any]:
        """Send animated dice/game."""
        payload: dict[str, Any] = {
            "chat_id": chat_id,
            "emoji": emoji,
            "disable_notification": disable_notification,
        }
        if reply_markup is not None:
            payload["reply_markup"] = reply_markup
        if inline_keyboard is not None:
            payload["inline_keyboard"] = inline_keyboard
        if keyboard is not None:
            payload["keyboard"] = keyboard
        if reply_to_message_id is not None:
            payload["reply_to_message_id"] = reply_to_message_id
        if message_thread_id is not None:
            payload["message_thread_id"] = message_thread_id
        if bot_id is not None:
            payload["bot_id"] = bot_id

        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/telegram/send_dice",
            data=payload,
        )

    async def async_telegram_send_venue(
        self,
        chat_id: int | str,
        latitude: float,
        longitude: float,
        title: str,
        address: str,
        foursquare_id: str | None = None,
        foursquare_type: str | None = None,
        google_place_id: str | None = None,
        google_place_type: str | None = None,
        reply_markup: Any = None,
        inline_keyboard: Any = None,
        keyboard: Any = None,
        disable_notification: bool = False,
        reply_to_message_id: int | None = None,
        message_thread_id: int | None = None,
        bot_id: int | str | None = None,
    ) -> dict[str, Any]:
        """Send venue / POI."""
        payload: dict[str, Any] = {
            "chat_id": chat_id,
            "latitude": latitude,
            "longitude": longitude,
            "title": title,
            "address": address,
            "disable_notification": disable_notification,
        }
        if foursquare_id is not None:
            payload["foursquare_id"] = foursquare_id
        if foursquare_type is not None:
            payload["foursquare_type"] = foursquare_type
        if google_place_id is not None:
            payload["google_place_id"] = google_place_id
        if google_place_type is not None:
            payload["google_place_type"] = google_place_type
        if reply_markup is not None:
            payload["reply_markup"] = reply_markup
        if inline_keyboard is not None:
            payload["inline_keyboard"] = inline_keyboard
        if keyboard is not None:
            payload["keyboard"] = keyboard
        if reply_to_message_id is not None:
            payload["reply_to_message_id"] = reply_to_message_id
        if message_thread_id is not None:
            payload["message_thread_id"] = message_thread_id
        if bot_id is not None:
            payload["bot_id"] = bot_id

        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/telegram/send_venue",
            data=payload,
        )

    async def async_telegram_send_contact(
        self,
        chat_id: int | str,
        phone_number: str,
        first_name: str,
        last_name: str | None = None,
        vcard: str | None = None,
        reply_markup: Any = None,
        inline_keyboard: Any = None,
        keyboard: Any = None,
        disable_notification: bool = False,
        reply_to_message_id: int | None = None,
        message_thread_id: int | None = None,
        bot_id: int | str | None = None,
    ) -> dict[str, Any]:
        """Send contact / vCard."""
        payload: dict[str, Any] = {
            "chat_id": chat_id,
            "phone_number": phone_number,
            "first_name": first_name,
            "disable_notification": disable_notification,
        }
        if last_name is not None:
            payload["last_name"] = last_name
        if vcard is not None:
            payload["vcard"] = vcard
        if reply_markup is not None:
            payload["reply_markup"] = reply_markup
        if inline_keyboard is not None:
            payload["inline_keyboard"] = inline_keyboard
        if keyboard is not None:
            payload["keyboard"] = keyboard
        if reply_to_message_id is not None:
            payload["reply_to_message_id"] = reply_to_message_id
        if message_thread_id is not None:
            payload["message_thread_id"] = message_thread_id
        if bot_id is not None:
            payload["bot_id"] = bot_id

        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/telegram/send_contact",
            data=payload,
        )

    async def async_telegram_edit_message_media(
        self,
        chat_id: int | str,
        message_id: int,
        media: Any,
        media_type: str = "photo",
        caption: str | None = None,
        parse_mode: str | None = "HTML",
        reply_markup: Any = None,
        inline_keyboard: Any = None,
        bot_id: int | str | None = None,
    ) -> dict[str, Any]:
        """Edit message media in place (ideal for camera updates)."""
        payload: dict[str, Any] = {
            "chat_id": chat_id,
            "message_id": message_id,
            "media": media,
            "media_type": media_type,
        }
        if caption is not None:
            payload["caption"] = caption
        if parse_mode is not None:
            payload["parse_mode"] = parse_mode
        if reply_markup is not None:
            payload["reply_markup"] = reply_markup
        if inline_keyboard is not None:
            payload["inline_keyboard"] = inline_keyboard
        if bot_id is not None:
            payload["bot_id"] = bot_id

        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/telegram/edit_message_media",
            data=payload,
        )

    async def async_telegram_edit_live_location(
        self,
        chat_id: int | str,
        message_id: int,
        latitude: float,
        longitude: float,
        reply_markup: Any = None,
        inline_keyboard: Any = None,
        bot_id: int | str | None = None,
    ) -> dict[str, Any]:
        """Update live location coordinates."""
        payload: dict[str, Any] = {
            "chat_id": chat_id,
            "message_id": message_id,
            "latitude": latitude,
            "longitude": longitude,
        }
        if reply_markup is not None:
            payload["reply_markup"] = reply_markup
        if inline_keyboard is not None:
            payload["inline_keyboard"] = inline_keyboard
        if bot_id is not None:
            payload["bot_id"] = bot_id

        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/telegram/edit_live_location",
            data=payload,
        )

    async def async_telegram_stop_live_location(
        self,
        chat_id: int | str,
        message_id: int,
        reply_markup: Any = None,
        inline_keyboard: Any = None,
        bot_id: int | str | None = None,
    ) -> dict[str, Any]:
        """Stop live location transmission."""
        payload: dict[str, Any] = {
            "chat_id": chat_id,
            "message_id": message_id,
        }
        if reply_markup is not None:
            payload["reply_markup"] = reply_markup
        if inline_keyboard is not None:
            payload["inline_keyboard"] = inline_keyboard
        if bot_id is not None:
            payload["bot_id"] = bot_id

        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/telegram/stop_live_location",
            data=payload,
        )

    async def async_telegram_set_message_reaction(
        self,
        chat_id: int | str,
        message_id: int,
        reaction: str | list[str] = "👍",
        is_big: bool = False,
        bot_id: int | str | None = None,
    ) -> dict[str, Any]:
        """Set emoji reaction on message."""
        payload: dict[str, Any] = {
            "chat_id": chat_id,
            "message_id": message_id,
            "reaction": reaction,
            "is_big": is_big,
        }
        if bot_id is not None:
            payload["bot_id"] = bot_id

        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/telegram/set_message_reaction",
            data=payload,
        )
