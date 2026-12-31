import json
from typing import Any, Optional

from app.core.config import get_settings

try:
    import redis
except ImportError:  # pragma: no cover
    redis = None


class OptionalRedisClient:
    """Graceful Redis wrapper for optional caching and rate limiting."""

    def __init__(self) -> None:
        self._client = None
        settings = get_settings()
        if settings.REDIS_URL and redis is not None:
            try:
                client = redis.from_url(settings.REDIS_URL, decode_responses=True, socket_connect_timeout=1)
                client.ping()
                self._client = client
            except Exception:
                self._client = None

    @property
    def available(self) -> bool:
        return self._client is not None

    def get_json(self, key: str) -> Optional[Any]:
        if not self._client:
            return None
        try:
            raw = self._client.get(key)
            return json.loads(raw) if raw else None
        except Exception:
            return None

    def set_json(self, key: str, value: Any, ttl_seconds: int = 30) -> None:
        if not self._client:
            return
        try:
            self._client.setex(key, ttl_seconds, json.dumps(value, default=str))
        except Exception:
            pass

    def delete_prefix(self, prefix: str) -> None:
        if not self._client:
            return
        try:
            keys = list(self._client.scan_iter(f"{prefix}*"))
            if keys:
                self._client.delete(*keys)
        except Exception:
            pass

    def check_rate_limit(self, key: str, limit: int = 60, window_seconds: int = 60) -> bool:
        if not self._client:
            return True
        try:
            count = self._client.incr(key)
            if count == 1:
                self._client.expire(key, window_seconds)
            return count <= limit
        except Exception:
            return True


redis_client = OptionalRedisClient()
