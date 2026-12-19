from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modules.customers.repositories.customer_repository import (
    clear_primary_addresses,
    create_customer_address,
    delete_customer_address,
    get_address_by_id,
    get_customer_by_id,
    update_customer_address,
)
from app.modules.customers.schemas.address import (
    CustomerAddressCreate,
    CustomerAddressUpdate,
)
from app.modules.customers.services.customer_service import get_customer_or_404


def list_customer_addresses(
    db: Session,
    customer_id: UUID,
):
    customer = get_customer_or_404(db, customer_id)

    return customer.addresses


def create_address(
    db: Session,
    customer_id: UUID,
    data: CustomerAddressCreate,
):
    customer = get_customer_or_404(db, customer_id)

    address_data = data.model_dump()
    address_data["state"] = address_data["state"].upper()

    is_first_address = len(customer.addresses) == 0

    if address_data["is_primary"] or is_first_address:
        clear_primary_addresses(db, customer_id)
        address_data["is_primary"] = True

    try:
        address = create_customer_address(
            db,
            customer_id,
            address_data,
        )

        address_id = address.id
        db.commit()

        return get_address_by_id(db, address_id, customer_id)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não foi possível cadastrar o endereço.",
        )


def update_address(
    db: Session,
    customer_id: UUID,
    address_id: UUID,
    data: CustomerAddressUpdate,
):
    customer = get_customer_or_404(db, customer_id)

    address = get_address_by_id(
        db,
        address_id,
        customer_id,
    )

    if address is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Endereço não encontrado para este cliente.",
        )

    address_data = data.model_dump(exclude_unset=True)

    required_fields = {
        "street",
        "number",
        "neighborhood",
        "city",
        "state",
        "label",
    }

    for field in required_fields:
        if field in address_data and address_data[field] is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"O campo '{field}' não pode ser nulo.",
            )

    if "state" in address_data and address_data["state"] is not None:
        address_data["state"] = address_data["state"].upper()

    if address_data.get("is_primary") is True:
        clear_primary_addresses(
            db,
            customer_id,
            exclude_address_id=address_id,
        )

    was_primary = address.is_primary

    try:
        update_customer_address(
            db,
            address,
            address_data,
        )

        if was_primary and address_data.get("is_primary") is False:
            other_addresses = [
                item for item in customer.addresses
                if item.id != address_id
            ]

            if other_addresses and not any(
                item.is_primary for item in other_addresses
            ):
                other_addresses[0].is_primary = True

        db.commit()

        return get_address_by_id(db, address_id, customer_id)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não foi possível atualizar o endereço.",
        )


def remove_address(
    db: Session,
    customer_id: UUID,
    address_id: UUID,
):
    customer = get_customer_or_404(db, customer_id)

    address = get_address_by_id(
        db,
        address_id,
        customer_id,
    )

    if address is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Endereço não encontrado para este cliente.",
        )

    was_primary = address.is_primary

    try:
        delete_customer_address(db, address)

        if was_primary:
            remaining_addresses = [
                item for item in customer.addresses
                if item.id != address_id
            ]

            if remaining_addresses:
                remaining_addresses[0].is_primary = True

        db.commit()

        return {
            "message": "Endereço removido com sucesso."
        }

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não foi possível remover o endereço.",
        )
