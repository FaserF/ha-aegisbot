"""Extracted methods (part 1) for AegisBotApiClient."""
# mypy: ignore-errors

from __future__ import annotations

import socket
from typing import Any

import aiohttp

try:
    from asyncio import timeout as asyncio_timeout
except ImportError:
    from async_timeout import timeout as asyncio_timeout  # type: ignore[no-redef]

from .api import (
    AegisBotApiClientAuthenticationError,
    AegisBotApiClientCommunicationError,
    AegisBotApiClientError,
)


class _AegisBotApiClientPart1Mixin:
    """Mixin part 1 for AegisBotApiClient."""

    async def async_telegram_forward_message(
        self,
        chat_id: int | str,
        from_chat_id: int | str,
        message_id: int,
        disable_notification: bool = False,
        message_thread_id: int | None = None,
        bot_id: int | str | None = None,
    ) -> dict[str, Any]:
        """Forward message."""
        payload: dict[str, Any] = {
            "chat_id": chat_id,
            "from_chat_id": from_chat_id,
            "message_id": message_id,
            "disable_notification": disable_notification,
        }
        if message_thread_id is not None:
            payload["message_thread_id"] = message_thread_id
        if bot_id is not None:
            payload["bot_id"] = bot_id

        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/telegram/forward_message",
            data=payload,
        )

    async def async_telegram_copy_message(
        self,
        chat_id: int | str,
        from_chat_id: int | str,
        message_id: int,
        caption: str | None = None,
        parse_mode: str | None = "HTML",
        reply_markup: Any = None,
        inline_keyboard: Any = None,
        keyboard: Any = None,
        disable_notification: bool = False,
        message_thread_id: int | None = None,
        bot_id: int | str | None = None,
    ) -> dict[str, Any]:
        """Copy message."""
        payload: dict[str, Any] = {
            "chat_id": chat_id,
            "from_chat_id": from_chat_id,
            "message_id": message_id,
            "disable_notification": disable_notification,
        }
        if caption is not None:
            payload["caption"] = caption
        if parse_mode is not None:
            payload["parse_mode"] = parse_mode
        if reply_markup is not None:
            payload["reply_markup"] = reply_markup
        if inline_keyboard is not None:
            payload["inline_keyboard"] = inline_keyboard
        if keyboard is not None:
            payload["keyboard"] = keyboard
        if message_thread_id is not None:
            payload["message_thread_id"] = message_thread_id
        if bot_id is not None:
            payload["bot_id"] = bot_id

        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/telegram/copy_message",
            data=payload,
        )

    async def async_telegram_pin_message(
        self,
        chat_id: int | str,
        message_id: int,
        disable_notification: bool = False,
        bot_id: int | str | None = None,
    ) -> dict[str, Any]:
        """Pin message in chat."""
        payload: dict[str, Any] = {
            "chat_id": chat_id,
            "message_id": message_id,
            "disable_notification": disable_notification,
        }
        if bot_id is not None:
            payload["bot_id"] = bot_id

        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/telegram/pin_message",
            data=payload,
        )

    async def async_telegram_unpin_message(
        self,
        chat_id: int | str,
        message_id: int | None = None,
        bot_id: int | str | None = None,
    ) -> dict[str, Any]:
        """Unpin message in chat."""
        payload: dict[str, Any] = {"chat_id": chat_id}
        if message_id is not None:
            payload["message_id"] = message_id
        if bot_id is not None:
            payload["bot_id"] = bot_id

        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/telegram/unpin_message",
            data=payload,
        )

    async def async_telegram_unpin_all_messages(
        self,
        chat_id: int | str,
        bot_id: int | str | None = None,
    ) -> dict[str, Any]:
        """Unpin all messages in chat."""
        payload: dict[str, Any] = {"chat_id": chat_id}
        if bot_id is not None:
            payload["bot_id"] = bot_id

        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/telegram/unpin_all_messages",
            data=payload,
        )

    async def async_telegram_create_forum_topic(
        self,
        chat_id: int | str,
        name: str,
        icon_color: int | None = None,
        icon_custom_emoji_id: str | None = None,
        bot_id: int | str | None = None,
    ) -> dict[str, Any]:
        """Create forum topic in supergroup."""
        payload: dict[str, Any] = {
            "chat_id": chat_id,
            "name": name,
        }
        if icon_color is not None:
            payload["icon_color"] = icon_color
        if icon_custom_emoji_id is not None:
            payload["icon_custom_emoji_id"] = icon_custom_emoji_id
        if bot_id is not None:
            payload["bot_id"] = bot_id

        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/telegram/forum_topic/create",
            data=payload,
        )

    async def async_telegram_edit_forum_topic(
        self,
        chat_id: int | str,
        message_thread_id: int,
        name: str | None = None,
        icon_custom_emoji_id: str | None = None,
        bot_id: int | str | None = None,
    ) -> dict[str, Any]:
        """Edit forum topic."""
        payload: dict[str, Any] = {
            "chat_id": chat_id,
            "message_thread_id": message_thread_id,
        }
        if name is not None:
            payload["name"] = name
        if icon_custom_emoji_id is not None:
            payload["icon_custom_emoji_id"] = icon_custom_emoji_id
        if bot_id is not None:
            payload["bot_id"] = bot_id

        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/telegram/forum_topic/edit",
            data=payload,
        )

    async def async_telegram_close_forum_topic(
        self,
        chat_id: int | str,
        message_thread_id: int,
        bot_id: int | str | None = None,
    ) -> dict[str, Any]:
        """Close forum topic."""
        payload: dict[str, Any] = {
            "chat_id": chat_id,
            "message_thread_id": message_thread_id,
        }
        if bot_id is not None:
            payload["bot_id"] = bot_id

        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/telegram/forum_topic/close",
            data=payload,
        )

    async def async_telegram_reopen_forum_topic(
        self,
        chat_id: int | str,
        message_thread_id: int,
        bot_id: int | str | None = None,
    ) -> dict[str, Any]:
        """Reopen forum topic."""
        payload: dict[str, Any] = {
            "chat_id": chat_id,
            "message_thread_id": message_thread_id,
        }
        if bot_id is not None:
            payload["bot_id"] = bot_id

        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/telegram/forum_topic/reopen",
            data=payload,
        )

    async def async_telegram_delete_forum_topic(
        self,
        chat_id: int | str,
        message_thread_id: int,
        bot_id: int | str | None = None,
    ) -> dict[str, Any]:
        """Delete forum topic."""
        payload: dict[str, Any] = {
            "chat_id": chat_id,
            "message_thread_id": message_thread_id,
        }
        if bot_id is not None:
            payload["bot_id"] = bot_id

        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/telegram/forum_topic/delete",
            data=payload,
        )

    async def async_telegram_set_chat_title(
        self,
        chat_id: int | str,
        title: str,
        bot_id: int | str | None = None,
    ) -> dict[str, Any]:
        """Set chat title."""
        payload: dict[str, Any] = {
            "chat_id": chat_id,
            "title": title,
        }
        if bot_id is not None:
            payload["bot_id"] = bot_id

        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/telegram/chat/set_title",
            data=payload,
        )

    async def async_telegram_set_chat_description(
        self,
        chat_id: int | str,
        description: str,
        bot_id: int | str | None = None,
    ) -> dict[str, Any]:
        """Set chat description."""
        payload: dict[str, Any] = {
            "chat_id": chat_id,
            "description": description,
        }
        if bot_id is not None:
            payload["bot_id"] = bot_id

        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/telegram/chat/set_description",
            data=payload,
        )

    async def async_get_telegram_bots(self) -> list[dict[str, Any]]:
        """Get all configured Telegram bots from AegisBot."""
        res = await self._api_wrapper(
            method="get",
            url=f"{self._url}/api/v1/telegram/bots",
        )
        return res.get("bots", [])

    async def async_sync_commands(
        self, commands: list[dict[str, str]], bot_id: int | str | None = None
    ) -> dict[str, Any]:
        """Sync commands to Telegram bot."""
        payload: dict[str, Any] = {"commands": commands}
        if bot_id is not None:
            payload["bot_id"] = bot_id
        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/telegram/sync_commands",
            data=payload,
        )

    async def async_telegram_get_allowed_chats(self) -> list[Any]:
        """Get allowed chat IDs from AegisBot."""
        res = await self._api_wrapper(
            method="get",
            url=f"{self._url}/api/v1/telegram/allowed_chats",
        )
        return res.get("allowed_chat_ids", [])

    async def async_telegram_set_allowed_chats(
        self, allowed_chat_ids: list[Any] | str
    ) -> dict[str, Any]:
        """Sync allowed chat IDs to AegisBot."""
        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/telegram/allowed_chats",
            data={"allowed_chat_ids": allowed_chat_ids},
        )

    async def async_register_ha_webhook(
        self,
        webhook_id: str,
        ha_url: str | None = None,
        allowed_chat_ids: list[Any] | str | None = None,
        webhook_secret: str | None = None,
    ) -> dict[str, Any]:
        """Register Home Assistant Webhook ID with AegisBot for real-time event push."""
        payload: dict[str, Any] = {"webhook_id": webhook_id}
        if ha_url:
            payload["ha_url"] = ha_url
        if allowed_chat_ids is not None:
            payload["allowed_chat_ids"] = allowed_chat_ids
        if webhook_secret:
            payload["webhook_secret"] = webhook_secret

        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/telegram/register_webhook",
            data=payload,
        )

    async def _api_wrapper(
        self,
        method: str,
        url: str,
        data: dict | None = None,
        headers: dict | None = None,
    ) -> Any:
        """Get information from the API."""
        if headers is None:
            headers = {}
        headers["Authorization"] = f"Bearer {self._api_key}"

        try:
            # Use asyncio_timeout for modern Python / Home Assistant compatibility
            async with asyncio_timeout(20):
                response = await self._session.request(
                    method=method,
                    url=url,
                    headers=headers,
                    json=data,
                )
                if response.status in (401, 403):
                    raise AegisBotApiClientAuthenticationError(
                        f"Invalid credentials (HTTP {response.status})",
                    )
                if response.status >= 400:
                    detail = ""
                    try:
                        err_body = await response.json(content_type=None)
                        if isinstance(err_body, dict):
                            raw_detail = err_body.get("detail") or err_body.get("description") or err_body.get("error")
                            detail = str(raw_detail or "")[:400]
                        elif err_body:
                            detail = str(err_body)[:400]
                    except Exception:
                        try:
                            detail = (await response.text())[:400]
                        except Exception:
                            detail = ""
                    msg = f"HTTP {response.status} from {url}"
                    if detail:
                        msg = f"{msg}: {detail}"
                    raise AegisBotApiClientCommunicationError(msg)
                return await response.json()

        except TimeoutError as exception:
            raise AegisBotApiClientCommunicationError(
                f"Timeout error fetching information from API ({url}): {exception}",
            ) from exception
        except (aiohttp.ClientError, socket.gaierror) as exception:
            raise AegisBotApiClientCommunicationError(
                f"Error fetching information from API ({url}): {exception}",
            ) from exception
        except AegisBotApiClientError:
            raise
        except Exception as exception:  # pylint: disable=broad-except
            raise AegisBotApiClientError(
                f"Unexpected error: {exception}"
            ) from exception
