
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.database.connection import get_db
from app.modules.customer_auth.dependencies import get_current_customer
from app.modules.customer_auth.schemas import (
    CustomerAccountResponse,
    CustomerLoginRequest,
    CustomerRegisterRequest,
    CustomerRegistrationResponse,
)
from app.modules.customer_auth.services import (
    authenticate_customer,
    generate_customer_token,
    register_customer,
)
from app.modules.customers.models.customer_account import CustomerAccount


router = APIRouter(
    prefix="/customer-auth",
    tags=["Customer Authentication"],
)


@router.post(
    "/register",
    response_model=CustomerRegistrationResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(
    data: CustomerRegisterRequest,
    db: Session = Depends(get_db),
):
    register_customer(db, data)

    return {
        "message": "Conta criada com sucesso. Você já pode entrar.",
    }


@router.post("/login")
def login(
    data: CustomerLoginRequest,
    response: Response,
    db: Session = Depends(get_db),
):
    account = authenticate_customer(
        db,
        str(data.email),
        data.password,
    )

    if account is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="E-mail ou senha incorretos.",
        )

    token = generate_customer_token(account)

    response.set_cookie(
        key=settings.CUSTOMER_AUTH_COOKIE_NAME,
        value=token,
        httponly=True,
        secure=settings.AUTH_COOKIE_SECURE,
        samesite=settings.AUTH_COOKIE_SAMESITE,
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        path="/",
    )

    return {
        "message": "Autenticação realizada com sucesso.",
    }


@router.get(
    "/me",
    response_model=CustomerAccountResponse,
)
def get_customer_session(
    account: CustomerAccount = Depends(get_current_customer),
):
    return CustomerAccountResponse(
        id=account.id,
        name=account.customer.name,
        email=account.email,
        phone=account.customer.phone,
    )


@router.post(
    "/logout",
    status_code=status.HTTP_204_NO_CONTENT,
)
def logout(response: Response):
    response.delete_cookie(
        key=settings.CUSTOMER_AUTH_COOKIE_NAME,
        path="/",
        secure=settings.AUTH_COOKIE_SECURE,
        httponly=True,
        samesite=settings.AUTH_COOKIE_SAMESITE,
    )

    response.status_code = status.HTTP_204_NO_CONTENT
    return response
