"""Structured logging configuration with request correlation IDs and PII sanitization."""

import contextvars
import logging
import sys
from typing import Any, Dict

request_id_ctx: contextvars.ContextVar[str] = contextvars.ContextVar(
    "request_id", default="-"
)


class RequestContextFilter(logging.Filter):
    """Attach the current request ID to each log record."""

    def filter(self, record: logging.LogRecord) -> bool:
        record.request_id = request_id_ctx.get("-")
        return True


def redact_sensitive(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Redact credential or location-identifying fields before logging."""
    sensitive_keys = {"password", "token", "secret", "api_key", "email", "authorization"}
    cleaned: Dict[str, Any] = {}
    for key, value in payload.items():
        if key.lower() in sensitive_keys:
            cleaned[key] = "[REDACTED]"
        else:
            cleaned[key] = value
    return cleaned


def configure_logging(level: str = "INFO") -> None:
    """Configure root logger formatting with request correlation metadata."""
    log_level = getattr(logging, level.upper(), logging.INFO)
    handler = logging.StreamHandler(sys.stdout)
    handler.addFilter(RequestContextFilter())
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | req=%(request_id)s | %(name)s | %(message)s"
    )
    handler.setFormatter(formatter)

    root_logger = logging.getLogger()
    root_logger.handlers.clear()
    root_logger.addHandler(handler)
    root_logger.setLevel(log_level)
