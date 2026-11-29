"""Session token signing, password hashing, and user ownership guards."""

import base64
import hashlib
import hmac
import json
import secrets
import time
from typing import Any, Dict, Optional

from app.core.config import get_settings
from app.core.exceptions import ForbiddenAccessError, UnauthorizedAccessError

TOKEN_TTL_SECONDS = 60 * 60 * 24 * 30  # 30 days


def _b64_encode(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def _b64_decode(encoded: str) -> bytes:
    padding = "=" * (-len(encoded) % 4)
    return base64.urlsafe_b64decode(encoded + padding)


def hash_password(password: str) -> str:
    """Hash a password with a random salt using scrypt."""
    salt = secrets.token_bytes(16)
    derived = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=2**14,
        r=8,
        p=1,
    )
    return f"scrypt${_b64_encode(salt)}${_b64_encode(derived)}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Verify a plaintext password against a stored scrypt digest."""
    try:
        scheme, salt_b64, digest_b64 = stored_hash.split("$", 2)
        if scheme != "scrypt":
            return False
        salt = _b64_decode(salt_b64)
        expected = _b64_decode(digest_b64)
        actual = hashlib.scrypt(
            password.encode("utf-8"),
            salt=salt,
            n=2**14,
            r=8,
            p=1,
        )
        return hmac.compare_digest(actual, expected)
    except Exception:
        return False


def create_session_token(
    user_id: str,
    is_anonymous: bool = True,
    ttl_seconds: int = TOKEN_TTL_SECONDS,
) -> str:
    """Create a signed HMAC-SHA256 bearer token scoped to a user ID."""
    settings = get_settings()
    now = int(time.time())
    payload = {
        "sub": user_id,
        "anon": is_anonymous,
        "iat": now,
        "exp": now + ttl_seconds,
        "jti": secrets.token_hex(8),
    }
    payload_bytes = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode(
        "utf-8"
    )
    encoded_payload = _b64_encode(payload_bytes)
    signature = hmac.new(
        settings.secret_key.encode("utf-8"),
        encoded_payload.encode("ascii"),
        hashlib.sha256,
    ).digest()
    return f"{encoded_payload}.{_b64_encode(signature)}"


def decode_session_token(token: str) -> Dict[str, Any]:
    """Verify signature and expiration of a session token."""
    settings = get_settings()
    try:
        encoded_payload, encoded_sig = token.split(".", 1)
        expected_sig = hmac.new(
            settings.secret_key.encode("utf-8"),
            encoded_payload.encode("ascii"),
            hashlib.sha256,
        ).digest()
        actual_sig = _b64_decode(encoded_sig)
        if not hmac.compare_digest(actual_sig, expected_sig):
            raise UnauthorizedAccessError("Invalid session token signature.")
        payload = json.loads(_b64_decode(encoded_payload).decode("utf-8"))
        if int(payload.get("exp", 0)) < int(time.time()):
            raise UnauthorizedAccessError("Session token has expired.")
        if not payload.get("sub"):
            raise UnauthorizedAccessError("Malformed session token subject.")
        return payload
    except UnauthorizedAccessError:
        raise
    except Exception as exc:
        raise UnauthorizedAccessError("Invalid session token.") from exc


def extract_bearer_token(
    authorization: Optional[str],
    x_session_token: Optional[str] = None,
) -> Optional[str]:
    """Extract session token from Authorization Bearer header or X-Session-Token."""
    if authorization and authorization.lower().startswith("bearer "):
        token = authorization[7:].strip()
        if token:
            return token
    if x_session_token:
        stripped = x_session_token.strip()
        if stripped:
            return stripped
    return None


def assert_resource_owner(resource_user_id: str, active_user_id: str) -> None:
    """Ensure the requesting user owns the requested persisted resource."""
    if resource_user_id != active_user_id:
        raise ForbiddenAccessError(
            "You do not have permission to access another user's private data."
        )
