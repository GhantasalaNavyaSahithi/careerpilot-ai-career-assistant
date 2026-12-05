from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.exceptions import AuthError
from app.core.security import decode_access_token
from app.database.session import get_db
from app.models import User

bearer = HTTPBearer(auto_error=False)


def get_current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer), db: Session = Depends(get_db)
) -> User:
    if not creds:
        raise AuthError("Please sign in to continue.")
    sub = decode_access_token(creds.credentials)
    user = db.get(User, int(sub)) if sub and sub.isdigit() else None
    if not user or not user.is_active:
        raise AuthError("Your session has expired. Please sign in again.")
    return user
