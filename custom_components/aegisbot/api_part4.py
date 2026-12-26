"""Extracted methods (part 4) for AegisBotApiClient."""
# mypy: ignore-errors

from __future__ import annotations

from typing import Any


class _AegisBotApiClientPart4Mixin:
    """Mixin part 4 for AegisBotApiClient."""

    async def async_sync_filters(self) -> dict:
        """Trigger global filter sync."""
        return await self._api_wrapper(
            method="post", url=f"{self._url}/api/v1/settings/sync"
        )

    async def async_send_message(
        self, group_id: int, text: str, message_thread_id: int | None = None
    ) -> dict:
        """Send a message to a group."""
        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/groups/{group_id}/message",
            data={"text": text, "message_thread_id": message_thread_id},
        )

    async def async_ban_user(
        self,
        group_id: int,
        user_id: int,
        duration: str | None = None,
        reason: str | None = None,
    ) -> dict[str, Any]:
        """Ban a user from a group."""
        data: dict[str, Any] = {"user_id": user_id}
        if duration:
            data["duration"] = duration
        if reason:
            data["reason"] = reason
        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/groups/{group_id}/ban",
            data=data,
        )

    async def async_unban_user(self, group_id: int, user_id: int) -> dict:
        """Unban a user from a group."""
        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/groups/{group_id}/unban",
            data={"user_id": user_id},
        )

    async def async_mute_user(
        self, group_id: int, user_id: int, duration: str, reason: str | None = None
    ) -> dict[str, Any]:
        """Mute a user in a group."""
        data: dict[str, Any] = {"user_id": user_id, "duration": duration}
        if reason:
            data["reason"] = reason
        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/groups/{group_id}/mute",
            data=data,
        )

    async def async_warn_user(self, group_id: int, user_id: int, reason: str) -> dict:
        """Warn a user in a group."""
        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/groups/{group_id}/warn",
            data={"user_id": user_id, "reason": reason},
        )

    async def async_broadcast(
        self,
        text: str,
        group_ids: list[int] | None = None,
        platform: str | None = None,
    ) -> dict[str, Any]:
        """Broadcast a message to multiple or all groups."""
        data: dict[str, Any] = {"text": text}
        if group_ids is not None:
            data["group_ids"] = group_ids
        if platform is not None:
            data["platform"] = platform
        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/broadcast",
            data=data,
        )

    async def async_get_reputation(self, user_id: int, group_id: int) -> dict[str, Any]:
        """Get reputation information for a user."""
        url = f"{self._url}/api/v1/reputation/{group_id}/member/{user_id}"
        return await self._api_wrapper(method="get", url=url)

    async def async_adjust_reputation(
        self,
        user_id: int,
        delta: int,
        reason: str | None = None,
        group_id: int | None = None,
    ) -> dict[str, Any]:
        """Adjust reputation score for a user."""
        gid = group_id or 0
        data: dict[str, Any] = {"score_delta": delta, "xp_delta": delta}
        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/reputation/{gid}/adjust/{user_id}",
            data=data,
        )

    async def async_apply_preset(
        self, group_id: int, preset_name: str
    ) -> dict[str, Any]:
        """Apply a security preset to a group."""
        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/templates/presets/apply/{preset_name}/{group_id}",
        )

    async def async_get_governance_report(
        self, group_id: int | None = None
    ) -> dict[str, Any]:
        """Get governance report."""
        gid = group_id or 1
        url = f"{self._url}/api/v1/report/governance/{gid}"
        return await self._api_wrapper(method="get", url=url)

    async def async_mark_notifications_read(
        self, notification_ids: list[str] | None = None
    ) -> dict[str, Any]:
        """Mark notifications as read."""
        if notification_ids:
            for notif_id in notification_ids:
                await self._api_wrapper(
                    method="post",
                    url=f"{self._url}/api/v1/notifications/{notif_id}/read",
                )
            return {"status": "success"}
        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/notifications/read-all",
        )

    async def async_maintenance_vacuum(self) -> dict[str, Any]:
        """Trigger database vacuum."""
        return await self._api_wrapper(
            method="post", url=f"{self._url}/api/v1/maintenance/vacuum"
        )

    async def async_maintenance_cleanup(
        self, days: int | None = None
    ) -> dict[str, Any]:
        """Trigger log and group cleanup."""
        data: dict[str, Any] = {}
        if days is not None:
            data["days"] = days
        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/maintenance/cleanup-groups",
            data=data if data else None,
        )

    async def async_maintenance_purge(self, group_id: int) -> dict[str, Any]:
        """Purge logs."""
        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/maintenance/purge-logs",
        )

    async def async_maintenance_live_test(self) -> dict[str, Any]:
        """Run maintenance live test suite."""
        return await self._api_wrapper(
            method="post", url=f"{self._url}/api/v1/maintenance/live-test-suite"
        )

    async def async_get_maintenance_status(self) -> dict[str, Any]:
        """Get maintenance status and database hygiene metrics."""
        return await self._api_wrapper(
            method="get", url=f"{self._url}/api/v1/maintenance/status"
        )

    async def async_get_whatsapp_status(self) -> dict[str, Any]:
        """Get WhatsApp integration status."""
        return await self._api_wrapper(
            method="get", url=f"{self._url}/api/v1/whatsapp/status"
        )

    async def async_whatsapp_action(
        self, action: str, data: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        """Trigger a WhatsApp bridge action."""
        payload: dict[str, Any] = {"action": action}
        if data:
            payload["data"] = data
        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/whatsapp/action",
            data=payload,
        )

    async def async_telegram_send_message(
        self,
        chat_id: int | str,
        text: str,
        parse_mode: str | None = "HTML",
        reply_markup: Any = None,
        inline_keyboard: Any = None,
        keyboard: Any = None,
        disable_notification: bool = False,
        reply_to_message_id: int | None = None,
        message_thread_id: int | None = None,
        bot_id: int | str | None = None,
        protect_content: bool | None = None,
        message_effect_id: str | None = None,
        link_preview_options: dict[str, Any] | None = None,
        reply_parameters: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Send a text message via Telegram."""
        payload: dict[str, Any] = {
            "chat_id": chat_id,
            "text": text,
            "parse_mode": parse_mode,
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
        if protect_content is not None:
            payload["protect_content"] = protect_content
        if message_effect_id is not None:
            payload["message_effect_id"] = message_effect_id
        if link_preview_options is not None:
            payload["link_preview_options"] = link_preview_options
        if reply_parameters is not None:
            payload["reply_parameters"] = reply_parameters

        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/telegram/send_message",
            data=payload,
        )

    async def async_telegram_send_photo(
        self,
        chat_id: int | str,
        file: Any,
        caption: str | None = None,
        parse_mode: str | None = "HTML",
        reply_markup: Any = None,
        inline_keyboard: Any = None,
        keyboard: Any = None,
        disable_notification: bool = False,
        reply_to_message_id: int | None = None,
        message_thread_id: int | None = None,
        bot_id: int | str | None = None,
        protect_content: bool | None = None,
        message_effect_id: str | None = None,
        has_spoiler: bool | None = None,
        show_caption_above_media: bool | None = None,
        reply_parameters: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Send a photo via Telegram."""
        payload: dict[str, Any] = {
            "chat_id": chat_id,
            "file": file,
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
        if reply_to_message_id is not None:
            payload["reply_to_message_id"] = reply_to_message_id
        if message_thread_id is not None:
            payload["message_thread_id"] = message_thread_id
        if bot_id is not None:
            payload["bot_id"] = bot_id
        if protect_content is not None:
            payload["protect_content"] = protect_content
        if message_effect_id is not None:
            payload["message_effect_id"] = message_effect_id
        if has_spoiler is not None:
            payload["has_spoiler"] = has_spoiler
        if show_caption_above_media is not None:
            payload["show_caption_above_media"] = show_caption_above_media
        if reply_parameters is not None:
            payload["reply_parameters"] = reply_parameters

        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/telegram/send_photo",
            data=payload,
        )

    async def async_telegram_send_video(
        self,
        chat_id: int | str,
        file: Any,
        caption: str | None = None,
        parse_mode: str | None = "HTML",
        reply_markup: Any = None,
        inline_keyboard: Any = None,
        keyboard: Any = None,
        disable_notification: bool = False,
        reply_to_message_id: int | None = None,
        message_thread_id: int | None = None,
        bot_id: int | str | None = None,
    ) -> dict[str, Any]:
        """Send a video via Telegram."""
        payload: dict[str, Any] = {
            "chat_id": chat_id,
            "file": file,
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
        if reply_to_message_id is not None:
            payload["reply_to_message_id"] = reply_to_message_id
        if message_thread_id is not None:
            payload["message_thread_id"] = message_thread_id
        if bot_id is not None:
            payload["bot_id"] = bot_id

        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/telegram/send_video",
            data=payload,
        )

    async def async_telegram_send_document(
        self,
        chat_id: int | str,
        file: Any,
        caption: str | None = None,
        parse_mode: str | None = "HTML",
        reply_markup: Any = None,
        inline_keyboard: Any = None,
        keyboard: Any = None,
        disable_notification: bool = False,
        reply_to_message_id: int | None = None,
        message_thread_id: int | None = None,
        bot_id: int | str | None = None,
    ) -> dict[str, Any]:
        """Send a document/file via Telegram."""
        payload: dict[str, Any] = {
            "chat_id": chat_id,
            "file": file,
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
        if reply_to_message_id is not None:
            payload["reply_to_message_id"] = reply_to_message_id
        if message_thread_id is not None:
            payload["message_thread_id"] = message_thread_id
        if bot_id is not None:
            payload["bot_id"] = bot_id

        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/telegram/send_document",
            data=payload,
        )

    async def async_telegram_send_animation(
        self,
        chat_id: int | str,
        file: Any,
        caption: str | None = None,
        parse_mode: str | None = "HTML",
        reply_markup: Any = None,
        inline_keyboard: Any = None,
        keyboard: Any = None,
        disable_notification: bool = False,
        reply_to_message_id: int | None = None,
        message_thread_id: int | None = None,
        bot_id: int | str | None = None,
    ) -> dict[str, Any]:
        """Send an animation (GIF) via Telegram."""
        payload: dict[str, Any] = {
            "chat_id": chat_id,
            "file": file,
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
        if reply_to_message_id is not None:
            payload["reply_to_message_id"] = reply_to_message_id
        if message_thread_id is not None:
            payload["message_thread_id"] = message_thread_id
        if bot_id is not None:
            payload["bot_id"] = bot_id

        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/telegram/send_animation",
            data=payload,
        )
