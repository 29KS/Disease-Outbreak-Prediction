from fastapi import APIRouter, Header, HTTPException

from app.schemas.user_schema import RegisterUser

# from app.services.auth_service import register_user

from app.schemas.login_schema import LoginUser

# from app.services.auth_service import login_user

from app.services.auth_service import (
    register_user,
    login_user,
    register_admin,
    login_admin
)
router = APIRouter(

    prefix="/auth",

    tags=["Authentication"]

)


@router.post("/register")

def register(user: RegisterUser):

    return register_user(user)


@router.post("/login")

def login(user: LoginUser):

    return login_user(user)

@router.post("/admin-register")
def admin_register(
    user: RegisterUser,
    x_admin_setup_key: str = Header(
        default=None,
        alias="X-Admin-Setup-Key"
    )
):
    if not x_admin_setup_key:
        raise HTTPException(
            status_code=403,
            detail="Admin setup key required"
        )

    return register_admin(user, x_admin_setup_key)


@router.post("/admin-login")
def admin_login(user: LoginUser):
    return login_admin(user)
