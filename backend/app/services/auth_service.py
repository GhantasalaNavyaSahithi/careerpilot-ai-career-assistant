from sqlalchemy.orm import Session

from app.core.exceptions import AuthError, ConflictError
from app.core.security import create_access_token, hash_password, verify_password
from app.repositories import user_repo
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserOut


def _token_response(user) -> TokenResponse:
    return TokenResponse(access_token=create_access_token(str(user.id)), user=UserOut.model_validate(user))


def register(db: Session, data: RegisterRequest) -> TokenResponse:
    if user_repo.get_by_email(db, data.email):
        raise ConflictError("An account with this email already exists.")
    user = user_repo.create(db, data.email, hash_password(data.password), data.full_name.strip())
    return _token_response(user)


def login(db: Session, data: LoginRequest) -> TokenResponse:
    user = user_repo.get_by_email(db, data.email)
    if not user or not verify_password(data.password, user.hashed_password) or not user.is_active:
        raise AuthError("Incorrect email or password.")
    return _token_response(user)
