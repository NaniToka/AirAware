"""HTTP security headers, request correlation IDs, and sliding-window rate limiter."""

import threading
import time
import uuid
from collections import defaultdict, deque
from typing import Deque, Dict

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.config import get_settings
from app.core.exceptions import error_payload
from app.core.logging import request_id_ctx


class SlidingWindowRateLimiter:
    """Thread-safe in-memory sliding-window rate limiter keyed by client and bucket."""

    def __init__(self, window_seconds: int = 60) -> None:
        self.window_seconds = window_seconds
        self._buckets: Dict[str, Deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def allow(self, key: str, max_requests: int) -> tuple[bool, int]:
        """Return whether a request is allowed and retry-after seconds if blocked."""
        now = time.monotonic()
        cutoff = now - self.window_seconds
        with self._lock:
            queue = self._buckets[key]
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

        try:
            if request.url.path.startswith("/api/"):
                settings = get_settings()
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
            return response
        finally:
            request_id_ctx.reset(token)
