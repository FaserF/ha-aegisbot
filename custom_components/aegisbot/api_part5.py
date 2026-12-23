"""Extracted methods (part 5) for AegisBotApiClient."""

from __future__ import annotations

from typing import Any

try:
    from asyncio import timeout as asyncio_timeout
except ImportError:
    pass  # type: ignore[no-redef]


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
