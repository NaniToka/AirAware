"""Authentication and isolated anonymous workspace session endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import ensure_user_preferences, get_current_user
from app.core.database import get_db
from app.core.exceptions import UnauthorizedAccessError, ValidationDomainError
from app.core.security import create_session_token, hash_password, verify_password
from app.models.db_models import User
from app.schemas.common import SupportedLanguage
from app.schemas.user import (
    AuthLoginRequest,
    AuthRegisterRequest,
    AuthSessionResponse,
)

router = APIRouter(prefix="/auth", tags=["authentication"])

# Pre-computed dummy scrypt hash used to equalize password verification timing for unknown emails.
_DUMMY_PASSWORD_HASH = hash_password("airaware-constant-time-dummy-password")


@router.post("/session", response_model=AuthSessionResponse)
def create_anonymous_session(
    preferred_language: SupportedLanguage = SupportedLanguage.EN,
    db: Session = Depends(get_db),
) -> AuthSessionResponse:
    """Bootstrap an isolated workspace session without collecting personal info."""
    user = User(
        display_name="Guest Explorer",
        preferred_language=preferred_language.value,
        is_anonymous=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    ensure_user_preferences(db, user)

    token = create_session_token(user.id, is_anonymous=True)
    return AuthSessionResponse(
        user_id=user.id,
        display_name=user.display_name,
        email=None,
        is_anonymous=True,
        preferred_language=SupportedLanguage(user.preferred_language),
        access_token=token,
    )


@router.post("/register", response_model=AuthSessionResponse, status_code=201)
def register_account(
    body: AuthRegisterRequest,
    db: Session = Depends(get_db),
) -> AuthSessionResponse:
    """Create a password-protected user account for persistent preferences and plans."""
    existing = db.query(User).filter(User.email == body.email.lower()).first()
    if existing is not None:
        raise ValidationDomainError("An account with this email already exists.")

    user = User(
        email=body.email.lower(),
        password_hash=hash_password(body.password),
        display_name=body.display_name.strip(),
        preferred_language=body.preferred_language.value,
        is_anonymous=False,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    ensure_user_preferences(db, user)

    token = create_session_token(user.id, is_anonymous=False)
    return AuthSessionResponse(
        user_id=user.id,
        display_name=user.display_name,
        email=user.email,
        is_anonymous=False,
        preferred_language=SupportedLanguage(user.preferred_language),
        access_token=token,
    )


@router.post("/login", response_model=AuthSessionResponse)
def login_account(
    body: AuthLoginRequest,
    db: Session = Depends(get_db),
) -> AuthSessionResponse:
    """Authenticate an existing account and return a scoped session token."""
    user = db.query(User).filter(User.email == body.email.lower()).first()
    if user is None or not user.password_hash:
        verify_password(body.password, _DUMMY_PASSWORD_HASH)
        raise UnauthorizedAccessError("Invalid email or password.")
    if not verify_password(body.password, user.password_hash):
        raise UnauthorizedAccessError("Invalid email or password.")

    token = create_session_token(user.id, is_anonymous=False)
    return AuthSessionResponse(
        user_id=user.id,
        display_name=user.display_name,
        email=user.email,
        is_anonymous=user.is_anonymous,
        preferred_language=SupportedLanguage(user.preferred_language),
        access_token=token,
    )


@router.get("/me", response_model=AuthSessionResponse)
def get_active_session(
    current_user: User = Depends(get_current_user),
) -> AuthSessionResponse:
    """Return active authenticated session metadata."""
    token = create_session_token(current_user.id, is_anonymous=current_user.is_anonymous)
    return AuthSessionResponse(
        user_id=current_user.id,
        display_name=current_user.display_name,
        email=current_user.email,
        is_anonymous=current_user.is_anonymous,
        preferred_language=SupportedLanguage(current_user.preferred_language),
        access_token=token,
    )
