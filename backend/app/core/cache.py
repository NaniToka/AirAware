"""Bounded TTL/LRU caching layer supporting in-memory storage and optional Redis backend."""

import json
import logging
import threading
import time
from collections import OrderedDict
from typing import Any, Optional, Tuple

from app.core.config import get_settings

logger = logging.getLogger(__name__)


class HybridTTLCache:
    """Cache JSON-serializable payloads with bounded LRU memory eviction and stale fallback."""

    def __init__(self, max_entries: int = 512) -> None:
        self.max_entries = max(32, max_entries)
        self._memory: "OrderedDict[str, Tuple[float, str]]" = OrderedDict()
        self._lock = threading.Lock()
        self._redis = None
        self._redis_checked = False

    def _get_redis(self):
        if self._redis_checked:
            return self._redis
        self._redis_checked = True
        settings = get_settings()
        if not settings.redis_url:
            return None
        try:
            import redis

            client = redis.Redis.from_url(
                settings.redis_url,
                decode_responses=True,
                socket_connect_timeout=2,
                socket_timeout=2,
            )
            client.ping()
            self._redis = client
            logger.info("Connected optional Redis cache.")
        except Exception as exc:
            logger.warning("Redis unavailable, using in-memory TTL cache: %s", exc)
            self._redis = None
        return self._redis

    def _prune_locked(self, now: float) -> None:
        expired_keys = [k for k, (exp, _) in self._memory.items() if now >= exp]
        for k in expired_keys:
            del self._memory[k]
        while len(self._memory) > self.max_entries:
            self._memory.popitem(last=False)

    def get(self, key: str) -> Optional[Any]:
        """Return cached object if present and unexpired, else None."""
        redis_client = self._get_redis()
        if redis_client is not None:
            try:
                raw = redis_client.get(key)
                if raw is not None:
                    return json.loads(raw)
            except Exception as exc:
                logger.debug("Redis read failed for %s: %s", key, exc)

        now = time.monotonic()
        with self._lock:
            entry = self._memory.get(key)
            if not entry:
                return None
            expires_at, raw_json = entry
            if now >= expires_at:
                del self._memory[key]
                return None
            self._memory.move_to_end(key)
            return json.loads(raw_json)

    def get_stale(self, key: str) -> Optional[Any]:
        """Return last known unexpired stale backup payload for degraded upstream fallback."""
        stale_key = f"stale:{key}"
        now = time.monotonic()
        with self._lock:
            entry = self._memory.get(stale_key)
            if not entry:
                return None
            expires_at, raw_json = entry
            if now >= expires_at:
                del self._memory[stale_key]
                return None
            self._memory.move_to_end(stale_key)
            return json.loads(raw_json)

    def set(self, key: str, value: Any, ttl_seconds: Optional[int] = None) -> None:
        """Store JSON-serializable payload with fresh TTL plus bounded stale backup."""
        settings = get_settings()
        ttl = ttl_seconds if ttl_seconds is not None else settings.cache_ttl_seconds
        serialized = json.dumps(value, default=str)

        redis_client = self._get_redis()
        if redis_client is not None:
            try:
                redis_client.setex(key, ttl, serialized)
            except Exception as exc:
                logger.debug("Redis write failed for %s: %s", key, exc)

        now = time.monotonic()
        with self._lock:
            self._memory[key] = (now + ttl, serialized)
            self._memory.move_to_end(key)
            stale_key = f"stale:{key}"
            self._memory[stale_key] = (now + max(ttl * 24, 86400), serialized)
            self._memory.move_to_end(stale_key)
            self._prune_locked(now)

    def clear(self) -> None:
        """Clear in-memory cache entries."""
        with self._lock:
            self._memory.clear()


app_cache = HybridTTLCache()
