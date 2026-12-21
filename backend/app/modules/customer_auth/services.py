
from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.modules.customer_auth.schemas import CustomerRegisterRequest
from app.modules.customers.models.customer import Customer
from app.modules.customers.models.customer_account import CustomerAccount


def register_customer(
    db: Session,
    data: CustomerRegisterRequest,
) -> None:
    email = str(data.email).strip().lower()

    existing_account = db.scalar(
        select(CustomerAccount).where(
            func.lower(CustomerAccount.email) == email
        )
    )

    if existing_account:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Já existe uma conta cadastrada com este e-mail.",
        )

    existing_customer = db.scalar(
        select(Customer).where(
            func.lower(Customer.email) == email
        )
    )

    if existing_customer:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "Já existe um cadastro de cliente com este e-mail. "
                "Entre em contato com a AJR para liberar seu acesso."
            ),
        )

    try:
        customer = Customer(
            name=data.name,
            phone=data.phone,
            whatsapp=data.whatsapp,
            email=email,
        )

        db.add(customer)
        db.flush()

        account = CustomerAccount(
            customer_id=customer.id,
            email=email,
            password_hash=hash_password(data.password),
        )

        db.add(account)
        db.commit()

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não foi possível criar a conta. Verifique se o e-mail já está cadastrado.",
        )

    except Exception:
        db.rollback()
        raise


def authenticate_customer(
    db: Session,
    email: str,
    password: str,
) -> CustomerAccount | None:
    normalized_email = email.strip().lower()

    account = db.scalar(
        select(CustomerAccount).where(
            func.lower(CustomerAccount.email) == normalized_email
        )
    )

    if account is None or not account.is_active:
        return None

    if not account.customer.is_active:
        return None

    if not verify_password(password, account.password_hash):
        return None

    return account


def generate_customer_token(account: CustomerAccount) -> str:
    from app.core.security import create_access_token

    return create_access_token(
        str(account.id),
        token_type="customer",
    )
