from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.connection import get_db
from app.modules.auth.schemas.auth import (
    AuthenticatedUserResponse,
    LoginRequest,
    TokenResponse,
)
from app.modules.auth.services.auth_service import (
    authenticate_user,
    generate_user_token,
)
from app.modules.users.models.user import User


router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/login",
    response_model=TokenResponse,
)
def login(
    data: LoginRequest,
    db: Session = Depends(get_db),
):
    user = authenticate_user(
        db,
        data.email,
        data.password,
    )

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="E-mail ou senha incorretos.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = generate_user_token(user)

    return TokenResponse(access_token=access_token)


@router.get(
    "/me",
    response_model=AuthenticatedUserResponse,
)
def get_authenticated_user(
    current_user: User = Depends(get_current_user),
):
    return AuthenticatedUserResponse(
        id=str(current_user.id),
        full_name=current_user.full_name,
        email=current_user.email,
    )