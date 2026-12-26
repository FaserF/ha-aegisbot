"""Extracted methods (part 5) for AegisBotApiClient."""
# mypy: ignore-errors

from __future__ import annotations

from typing import Any


class _AegisBotApiClientPart5Mixin:
    """Mixin part 5 for AegisBotApiClient."""

    async def async_get_data(self) -> dict:
        """Get data from the API."""
        return await self._api_wrapper(method="get", url=f"{self._url}/api/v1/health")

    async def async_get_all_locks(self) -> list[dict[str, Any]]:
        """Get all locks for all groups."""
        response = await self._api_wrapper(
            method="get", url=f"{self._url}/api/v1/locks/overview"
        )
        return response.get("data", [])

    async def async_get_security_intel(self) -> dict[str, Any]:
        """Get global security intelligence (threat map)."""
        return await self._api_wrapper(
            method="get", url=f"{self._url}/api/v1/groups/security/threat-map"
        )

    async def async_get_group_health(self) -> list[dict[str, Any]]:
        """Get health info for all groups."""
        response = await self._api_wrapper(
            method="get", url=f"{self._url}/api/v1/stats/analytics/group-health"
        )
        return response.get("data", [])

    async def async_get_stats(self) -> dict[str, Any]:
        """Get global statistics."""
        return await self._api_wrapper(
            method="get", url=f"{self._url}/api/v1/stats/overview"
        )

    async def async_get_locks(self, group_id: int) -> list[dict[str, Any]]:
        """Get locks for a group."""
        response = await self._api_wrapper(
            method="get", url=f"{self._url}/api/v1/locks/{group_id}"
        )
        return response.get("data", [])

    async def async_toggle_lock(
        self, group_id: int, lock_type: str, is_locked: bool
    ) -> dict:
        """Toggle a lock for a group."""
        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/locks/{group_id}/toggle",
            data={"lock_type": lock_type, "is_locked": is_locked},
        )

    async def async_get_hermes_connector_config(self) -> dict[str, Any]:
        """Get Hermes Connector configuration and active leader leases."""
        return await self._api_wrapper(
            method="get", url=f"{self._url}/api/v1/hermes-connector/config"
        )

    async def async_get_hermes_connector_analytics(
        self, hours: int = 24
    ) -> dict[str, Any]:
        """Get Hermes Connector token-savings analytics."""
        return await self._api_wrapper(
            method="get",
            url=f"{self._url}/api/v1/hermes-connector/analytics?hours={hours}",
        )

    async def async_update_hermes_connector_config(
        self, payload: dict[str, Any]
    ) -> dict[str, Any]:
        """Update Hermes Connector mode, persona, or flags."""
        return await self._api_wrapper(
            method="put",
            url=f"{self._url}/api/v1/hermes-connector/config",
            data=payload,
        )

    async def async_hermes_smart_notify(
        self, payload: dict[str, Any]
    ) -> dict[str, Any]:
        """Send a Bot API 9.x smart notification via AegisBot Hermes Connector."""
        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/hermes-connector/notify",
            data=payload,
        )

    async def async_hermes_ci_webhook(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Send or update a CI self-healing live card via AegisBot."""
        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/hermes-connector/ci-webhook",
            data=payload,
        )

    async def async_hermes_upsert_live_card(
        self, payload: dict[str, Any]
    ) -> dict[str, Any]:
        """Create or update an in-place Live-Card keyed by card_key."""
        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/hermes-connector/live-card",
            data=payload,
        )

    async def async_hermes_send_checklist(
        self, payload: dict[str, Any]
    ) -> dict[str, Any]:
        """Send a native Bot API 9.x checklist via AegisBot."""
        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/hermes-connector/checklist",
            data=payload,
        )

    async def async_hermes_send_draft(
        self, payload: dict[str, Any]
    ) -> dict[str, Any]:
        """Stream a partial draft via Bot API 9.x sendMessageDraft."""
        return await self._api_wrapper(
            method="post",
            url=f"{self._url}/api/v1/hermes-connector/draft",
            data=payload,
        )
