
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError

from app.config.settings import JWT_SECRET_KEY, ALGORITHM


security = HTTPBearer(auto_error=False)


def require_role(required_role: str):

    def role_checker(
        credentials: HTTPAuthorizationCredentials | None = Depends(security)
    ):
        # Token missing
        if credentials is None:
            raise HTTPException(
                status_code=401,
                detail="Authentication required"
            )

        # Verify token signature and expiry
        try:
            payload = jwt.decode(
                credentials.credentials,
                JWT_SECRET_KEY,
                algorithms=[ALGORITHM]
            )
        except JWTError:
            raise HTTPException(
                status_code=401,
                detail="Invalid or expired token"
            )

        # Verify user's role
        if payload.get("role") != required_role:
            raise HTTPException(
                status_code=403,
                detail="Access forbidden"
            )

        return payload

    return role_checker
