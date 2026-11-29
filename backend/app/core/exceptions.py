"""Domain exceptions and unified FastAPI JSON error handlers."""

import logging
from typing import Any, Dict, Optional

from fastapi import FastAPI, HTTPException, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

logger = logging.getLogger(__name__)


class AirAwareError(Exception):
    """Base domain error for AirAware AI services."""

    def __init__(
        self,
        message: str,
        code: str = "airaware_error",
        status_code: int = 500,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.code = code
        self.status_code = status_code
        self.details = details or {}


class ValidationDomainError(AirAwareError):
    """Raised when domain inputs violate environmental or coordinate constraints."""

    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None) -> None:
        super().__init__(
            message=message,
            code="validation_error",
            status_code=422,
            details=details,
        )


class UpstreamUnavailableError(AirAwareError):
    """Raised when an external weather or air-quality API cannot be reached."""

    def __init__(self, service: str, message: str) -> None:
        super().__init__(
            message=message,
            code="upstream_unavailable",
            status_code=503,
            details={"service": service},
        )


class UnauthorizedAccessError(AirAwareError):
    """Raised when authentication fails or session access is denied."""

    def __init__(self, message: str = "Authentication required") -> None:
        super().__init__(
            message=message,
            code="unauthorized",
            status_code=401,
        )


class ForbiddenAccessError(AirAwareError):
    """Raised when a user attempts to access another user's private resource."""

    def __init__(self, message: str = "Access to this resource is forbidden") -> None:
        super().__init__(
            message=message,
            code="forbidden",
            status_code=403,
        )


class RateLimitExceededError(AirAwareError):
    """Raised when a client exceeds the configured API rate limit."""

    def __init__(self, retry_after_seconds: int = 60) -> None:
        super().__init__(
            message="Rate limit exceeded. Please retry shortly.",
            code="rate_limit_exceeded",
            status_code=429,
            details={"retry_after_seconds": retry_after_seconds},
        )


def error_payload(
    code: str,
    message: str,
    details: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Build a consistent JSON error response payload."""
    return {
        "error": {
            "code": code,
            "message": message,
            "details": details or {},
        }
    }


def register_exception_handlers(app: FastAPI) -> None:
    """Register structured domain, validation, and fallback exception handlers."""

    @app.exception_handler(AirAwareError)
    async def handle_domain_error(
        _request: Request, exc: AirAwareError
    ) -> JSONResponse:
        headers: Dict[str, str] = {}
        if isinstance(exc, RateLimitExceededError):
            headers["Retry-After"] = str(exc.details.get("retry_after_seconds", 60))
        return JSONResponse(
            status_code=exc.status_code,
            content=error_payload(exc.code, exc.message, exc.details),
            headers=headers,
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(
        _request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content=error_payload(
                code="request_validation_error",
                message="Invalid request parameters.",
                details={"fields": jsonable_encoder(exc.errors())},
            ),
        )

    @app.exception_handler(HTTPException)
    async def handle_http_exception(
        _request: Request, exc: HTTPException
    ) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content=error_payload(
                code="http_error",
                message=str(exc.detail),
            ),
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(
        _request: Request, exc: Exception
    ) -> JSONResponse:
        logger.exception("Unhandled application error: %s", type(exc).__name__)
        return JSONResponse(
            status_code=500,
            content=error_payload(
                code="internal_server_error",
                message="An unexpected internal error occurred.",
            ),
        )
