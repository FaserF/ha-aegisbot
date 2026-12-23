"""AegisBot API Client."""

from __future__ import annotations

import aiohttp

try:
    from asyncio import timeout as asyncio_timeout
except ImportError:
    pass  # type: ignore[no-redef]


class AegisBotApiClientError(Exception):
    """Exception to indicate a general API error."""


class AegisBotApiClientCommunicationError(AegisBotApiClientError):
    """Exception to indicate a communication error."""


class AegisBotApiClientAuthenticationError(AegisBotApiClientError):
    """Exception to indicate an authentication error."""


from .api_part1 import _AegisBotApiClientPart1Mixin
from .api_part2 import _AegisBotApiClientPart2Mixin
from .api_part3 import _AegisBotApiClientPart3Mixin
from .api_part4 import _AegisBotApiClientPart4Mixin
from .api_part5 import _AegisBotApiClientPart5Mixin


class AegisBotApiClient(_AegisBotApiClientPart1Mixin, _AegisBotApiClientPart2Mixin, _AegisBotApiClientPart3Mixin, _AegisBotApiClientPart4Mixin, _AegisBotApiClientPart5Mixin):
    """API Client for AegisBot."""

    def __init__(
        self,
        url: str,
        api_key: str,
        session: aiohttp.ClientSession,
    ) -> None:
        """Sample API Client."""
        self._url = url.rstrip("/")
        self._api_key = api_key
        self._session = session



























    # ------------------------------------------------------------------
    # Telegram Proxy API (1:1 telegram_bot parity + Modern Features)
    # ------------------------------------------------------------------













































