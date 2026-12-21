
from uuid import UUID

import jwt
from fastapi import Depends, HTTPException, Request, status
from jwt.exceptions import InvalidTokenError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.database.connection import get_db
from app.modules.customers.models.customer_account import CustomerAccount


def get_current_customer(
    request: Request,
    db: Session = Depends(get_db),
) -> CustomerAccount:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Sessão do cliente inválida ou expirada.",
    )

    token = request.cookies.get(settings.CUSTOMER_AUTH_COOKIE_NAME)

    if not token:
        raise credentials_exception

    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
        )

        if payload.get("type") != "customer":
            raise credentials_exception

        subject = payload.get("sub")

        if not subject:
            raise credentials_exception

        account_id = UUID(subject)

    except (InvalidTokenError, ValueError, TypeError):
        raise credentials_exception

    account = db.get(CustomerAccount, account_id)

    if (
        account is None
        or not account.is_active
        or not account.customer.is_active
    ):
        raise credentials_exception

    return account
