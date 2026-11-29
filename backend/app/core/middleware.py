"""HTTP security headers, request correlation IDs, and bounded sliding-window rate limiter."""

import threading
import time
import uuid
from collections import OrderedDict, deque
from typing import Deque

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.config import get_settings
from app.core.exceptions import error_payload
from app.core.logging import request_id_ctx

_CSP_POLICY = (
    "default-src 'self'; "
    "script-src 'self'; "
    "style-src 'self' 'unsafe-inline'; "
    "img-src 'self' data: https://tile.openstreetmap.org https://*.tile.openstreetmap.org; "
    "connect-src 'self'; "
    "font-src 'self' data:; "
    "object-src 'none'; "
    "frame-ancestors 'none'; "
    "base-uri 'self'; "
    "form-action 'self'"
)


class SlidingWindowRateLimiter:
    """Thread-safe bounded sliding-window rate limiter keyed by client and bucket."""

    def __init__(self, window_seconds: int = 60, max_buckets: int = 4096) -> None:
        self.window_seconds = window_seconds
        self.max_buckets = max(64, max_buckets)
        self._buckets: "OrderedDict[str, Deque[float]]" = OrderedDict()
        self._lock = threading.Lock()

    def _evict_if_needed(self, cutoff: float) -> None:
        stale_keys = [
            key
            for key, queue in self._buckets.items()
            if not queue or queue[-1] <= cutoff
        ]
        for key in stale_keys:
            del self._buckets[key]
        while len(self._buckets) >= self.max_buckets:
            self._buckets.popitem(last=False)

    def allow(self, key: str, max_requests: int) -> tuple[bool, int]:
        """Return whether a request is allowed and retry-after seconds if blocked."""
        now = time.monotonic()
        cutoff = now - self.window_seconds
        with self._lock:
            queue = self._buckets.get(key)
            if queue is None:
                if len(self._buckets) >= self.max_buckets:
                    self._evict_if_needed(cutoff)
                queue = deque()
                self._buckets[key] = queue
            else:
                self._buckets.move_to_end(key)

            while queue and queue[0] <= cutoff:
                queue.popleft()

            if len(queue) >= max_requests:
                retry_after = max(1, int(self.window_seconds - (now - queue[0])) + 1)
                return False, retry_after
            queue.append(now)
            return True, 0

    def reset(self) -> None:
        """Clear all rate-limit counters (primarily for tests)."""
        with self._lock:
            self._buckets.clear()


rate_limiter = SlidingWindowRateLimiter(window_seconds=60)


class SecurityAndRateLimitMiddleware(BaseHTTPMiddleware):
    """Attach security headers, correlation IDs, and enforce API rate limits."""

    async def dispatch(self, request: Request, call_next):
        req_id = request.headers.get("X-Request-ID") or uuid.uuid4().hex[:12]
        token = request_id_ctx.set(req_id)
        settings = get_settings()

        try:
            if request.url.path.startswith("/api/"):
                client_ip = request.client.host if request.client else "unknown"
                is_ai_route = request.url.path.startswith("/api/v1/assistant")
                limit = (
                    settings.ai_rate_limit_per_minute
                    if is_ai_route
                    else settings.rate_limit_requests_per_minute
                )
                bucket_key = f"{client_ip}:{'ai' if is_ai_route else 'api'}"
                allowed, retry_after = rate_limiter.allow(bucket_key, limit)
                if not allowed:
                    return JSONResponse(
                        status_code=429,
                        content=error_payload(
                            code="rate_limit_exceeded",
                            message="Too many requests. Please wait before retrying.",
                            details={"retry_after_seconds": retry_after},
                        ),
                        headers={
                            "Retry-After": str(retry_after),
                            "X-Request-ID": req_id,
                        },
                    )

            response = await call_next(request)
            response.headers["X-Request-ID"] = req_id
            response.headers["X-Content-Type-Options"] = "nosniff"
            response.headers["X-Frame-Options"] = "DENY"
            response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
            response.headers["Permissions-Policy"] = (
                "camera=(), microphone=(), geolocation=(self)"
            )
            response.headers["Cross-Origin-Opener-Policy"] = "same-origin"
            response.headers["Cross-Origin-Resource-Policy"] = "same-origin"
            response.headers["X-Permitted-Cross-Domain-Policies"] = "none"
            if settings.is_production or request.url.scheme == "https":
                response.headers["Strict-Transport-Security"] = (
                    "max-age=31536000; includeSubDomains"
                )
            if not request.url.path.startswith(("/docs", "/redoc", "/openapi.json")):
                response.headers["Content-Security-Policy"] = _CSP_POLICY
            return response
        finally:
            request_id_ctx.reset(token)
