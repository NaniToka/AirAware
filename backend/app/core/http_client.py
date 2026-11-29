"""Shared asynchronous HTTP client helper with timeout and transient retry support."""

import logging
from typing import Any, Dict, Optional

import httpx

from app.core.config import get_settings
from app.core.exceptions import UpstreamUnavailableError

logger = logging.getLogger(__name__)


async def fetch_json(
    url: str,
    params: Optional[Dict[str, Any]] = None,
    service_name: str = "external_api",
    timeout_seconds: Optional[float] = None,
    client: Optional[httpx.AsyncClient] = None,
) -> Dict[str, Any]:
    """Perform a GET request and return decoded JSON, raising UpstreamUnavailableError on failure."""
    settings = get_settings()
    timeout = timeout_seconds or settings.http_timeout_seconds

    async def _do_get(http_client: httpx.AsyncClient) -> Dict[str, Any]:
        last_exc: Optional[Exception] = None
        for attempt in range(2):
            try:
                response = await http_client.get(url, params=params, timeout=timeout)
                response.raise_for_status()
                return response.json()
            except (httpx.TimeoutException, httpx.HTTPStatusError, httpx.RequestError) as exc:
                last_exc = exc
                logger.warning(
                    "%s request attempt %d failed: %s",
                    service_name,
                    attempt + 1,
                    type(exc).__name__,
                )
        raise UpstreamUnavailableError(
            service=service_name,
            message=f"{service_name} is temporarily unreachable ({type(last_exc).__name__}).",
        )

    if client is not None:
        return await _do_get(client)

    async with httpx.AsyncClient() as owned_client:
        return await _do_get(owned_client)
