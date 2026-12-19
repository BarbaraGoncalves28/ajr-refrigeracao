import re
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modules.customers.repositories.customer_repository import (
    activate_customer as repository_activate_customer,
    create_customer as repository_create_customer,
    create_customer_address,
    deactivate_customer as repository_deactivate_customer,
    get_customer_by_document,
    get_customer_by_id,
    list_customers as repository_list_customers,
    update_customer as repository_update_customer,
)
from app.modules.customers.schemas.customer import CustomerCreate, CustomerUpdate


def normalize_document(document: str | None) -> str | None:
    if document is None:
        return None

    normalized = re.sub(r"\D", "", document)

    if not normalized:
        return None

    if len(normalized) not in (11, 14):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Informe um CPF com 11 dígitos ou CNPJ com 14 dígitos.",
        )

    return normalized


def normalize_phone(phone: str) -> str:
    return re.sub(r"\D", "", phone)


def validate_document_checksum(document: str | None) -> None:
    if document is None:
        return

    if len(set(document)) == 1:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="CPF ou CNPJ inválido.",
        )

    if len(document) == 11:
        digits = [int(char) for char in document]

        first_sum = sum(
            digit * weight
            for digit, weight in zip(digits[:9], range(10, 1, -1))
        )
        first_digit = (first_sum * 10 % 11) % 10

        second_sum = sum(
            digit * weight
            for digit, weight in zip(digits[:10], range(11, 1, -1))
        )
        second_digit = (second_sum * 10 % 11) % 10

        if digits[9] != first_digit or digits[10] != second_digit:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="CPF inválido.",
            )

        return

    digits = [int(char) for char in document]
    weights_first = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    weights_second = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]

    first_sum = sum(
        digit * weight
        for digit, weight in zip(digits[:12], weights_first)
    )
    first_remainder = first_sum % 11
    first_digit = 0 if first_remainder < 2 else 11 - first_remainder

    second_sum = sum(
        digit * weight
        for digit, weight in zip(digits[:13], weights_second)
    )
    second_remainder = second_sum % 11
    second_digit = 0 if second_remainder < 2 else 11 - second_remainder

    if digits[12] != first_digit or digits[13] != second_digit:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="CNPJ inválido.",
        )


def ensure_unique_document(
    db: Session,
    document: str | None,
    exclude_id: UUID | None = None,
) -> None:
    if document is None:
        return

    existing_customer = get_customer_by_document(
        db,
        document,
        exclude_id,
    )

    if existing_customer:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Já existe um cliente cadastrado com esse CPF/CNPJ.",
        )


def get_customer_or_404(
    db: Session,
    customer_id: UUID,
    active_only: bool = True,
):
    customer = get_customer_by_id(db, customer_id)

    if customer is None or (active_only and not customer.is_active):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cliente não encontrado.",
        )

    return customer


def create_customer(
    db: Session,
    data: CustomerCreate,
):
    customer_data = data.model_dump(exclude={"addresses"})

    customer_data["phone"] = normalize_phone(customer_data["phone"])

    if customer_data["whatsapp"]:
        customer_data["whatsapp"] = normalize_phone(
            customer_data["whatsapp"]
        )

    if customer_data["email"]:
        customer_data["email"] = str(customer_data["email"]).lower()

    document = normalize_document(customer_data["document"])
    validate_document_checksum(document)
    ensure_unique_document(db, document)

    customer_data["document"] = document

    addresses = data.addresses

    if sum(address.is_primary for address in addresses) > 1:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="O cliente pode ter apenas um endereço principal.",
        )

    try:
        customer = repository_create_customer(db, customer_data)

        for address_data in addresses:
            address_values = address_data.model_dump()
            address_values["state"] = address_values["state"].upper()

            create_customer_address(
                db,
                customer.id,
                address_values,
            )

        if addresses and not any(
            address.is_primary for address in addresses
        ):
            addresses[0].is_primary = True

            customer.addresses[0].is_primary = True

        db.commit()

        return get_customer_by_id(db, customer.id)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não foi possível cadastrar o cliente. Verifique os dados informados.",
        )


def list_customers(
    db: Session,
    page: int = 1,
    page_size: int = 10,
    search: str | None = None,
    is_active: bool | None = True,
):
    if page < 1 or page_size < 1 or page_size > 100:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Parâmetros de paginação inválidos.",
        )

    customers, total = repository_list_customers(
        db=db,
        page=page,
        page_size=page_size,
        search=search,
        is_active=is_active,
    )

    return {
        "items": customers,
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": (total + page_size - 1) // page_size,
    }


def get_customer(
    db: Session,
    customer_id: UUID,
):
    return get_customer_or_404(db, customer_id)


def update_customer(
    db: Session,
    customer_id: UUID,
    data: CustomerUpdate,
):
    customer = get_customer_or_404(db, customer_id)

    customer_data = data.model_dump(exclude_unset=True)

    if "name" in customer_data and customer_data["name"] is not None:
        customer_data["name"] = customer_data["name"].strip()

    if "phone" in customer_data and customer_data["phone"] is not None:
        customer_data["phone"] = normalize_phone(customer_data["phone"])

    if "whatsapp" in customer_data and customer_data["whatsapp"]:
        customer_data["whatsapp"] = normalize_phone(
            customer_data["whatsapp"]
        )

    if "email" in customer_data and customer_data["email"]:
        customer_data["email"] = str(customer_data["email"]).lower()

    if "document" in customer_data:
        document = normalize_document(customer_data["document"])
        validate_document_checksum(document)
        ensure_unique_document(db, document, customer_id)
        customer_data["document"] = document

    try:
        repository_update_customer(db, customer, customer_data)
        db.commit()

        return get_customer_by_id(db, customer_id)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não foi possível atualizar o cliente. Verifique os dados informados.",
        )


def deactivate_customer(
    db: Session,
    customer_id: UUID,
):
    customer = get_customer_or_404(db, customer_id)

    try:
        repository_deactivate_customer(db, customer)
        db.commit()

        return get_customer_by_id(db, customer_id)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não foi possível desativar o cliente.",
        )


def activate_customer(
    db: Session,
    customer_id: UUID,
):
    customer = get_customer_or_404(
        db,
        customer_id,
        active_only=False,
    )

    try:
        repository_activate_customer(db, customer)
        db.commit()

        return get_customer_by_id(db, customer_id)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não foi possível ativar o cliente.",
        )
