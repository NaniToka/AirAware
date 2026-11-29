"""Shared asynchronous HTTP client pool with timeout and transient retry support."""

import asyncio
import logging
from typing import Any, Dict, Optional

import httpx

from app.core.config import get_settings
from app.core.exceptions import UpstreamUnavailableError

logger = logging.getLogger(__name__)

_shared_client: Optional[httpx.AsyncClient] = None
_shared_loop: Optional[asyncio.AbstractEventLoop] = None


def _get_or_create_shared_client() -> httpx.AsyncClient:
    """Return a loop-scoped persistent AsyncClient to reuse TCP/TLS keep-alive pools."""
    global _shared_client, _shared_loop
    loop = asyncio.get_running_loop()
    if (
        _shared_client is None
        or _shared_client.is_closed
        or _shared_loop is not loop
    ):
        _shared_client = httpx.AsyncClient(
            limits=httpx.Limits(max_connections=40, max_keepalive_connections=20),
            follow_redirects=False,
        )
        _shared_loop = loop
    return _shared_client


async def close_shared_http_client() -> None:
    """Gracefully close the pooled HTTP client during application shutdown."""
    global _shared_client, _shared_loop
    if _shared_client is not None and not _shared_client.is_closed:
        await _shared_client.aclose()
    _shared_client = None
    _shared_loop = None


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
    http_client = client if client is not None else _get_or_create_shared_client()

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
            if attempt == 0:
                await asyncio.sleep(0.15)
    raise UpstreamUnavailableError(
        service=service_name,
        message=f"{service_name} is temporarily unreachable ({type(last_exc).__name__}).",
    )
