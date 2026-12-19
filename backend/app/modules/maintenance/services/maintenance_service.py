
from datetime import datetime
from math import ceil
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.modules.customers.models.customer import Customer
from app.modules.equipment.models.equipment import Equipment
from app.modules.maintenance.repositories.maintenance_repository import (
    get_maintenance_by_id,
    list_maintenance_history,
)


def validate_timezone(value: datetime | None, field_name: str) -> None:
    if value is not None and value.tzinfo is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"O campo {field_name} deve conter informação de fuso horário.",
        )


def validate_history_filters(
    db: Session,
    customer_id: UUID | None = None,
    equipment_id: UUID | None = None,
    completed_from: datetime | None = None,
    completed_until: datetime | None = None,
) -> None:
    if customer_id is not None:
        customer = db.get(Customer, customer_id)

        if customer is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Cliente não encontrado.",
            )

    equipment = None

    if equipment_id is not None:
        equipment = db.get(Equipment, equipment_id)

        if equipment is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Equipamento não encontrado.",
            )

    if (
        equipment is not None
        and customer_id is not None
        and equipment.customer_id != customer_id
    ):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="O equipamento informado não pertence ao cliente selecionado.",
        )

    validate_timezone(completed_from, "completed_from")
    validate_timezone(completed_until, "completed_until")

    if (
        completed_from is not None
        and completed_until is not None
        and completed_from > completed_until
    ):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="A data inicial não pode ser posterior à data final.",
        )


def get_maintenance_history_service(
    db: Session,
    work_order_id: UUID,
):
    maintenance = get_maintenance_by_id(db, work_order_id)

    if maintenance is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Registro de manutenção não encontrado.",
        )

    return maintenance


def list_maintenance_history_service(
    db: Session,
    page: int = 1,
    page_size: int = 10,
    customer_id: UUID | None = None,
    equipment_id: UUID | None = None,
    completed_from: datetime | None = None,
    completed_until: datetime | None = None,
    search: str | None = None,
) -> dict:
    if page < 1:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="A página deve ser maior ou igual a 1.",
        )

    if page_size < 1 or page_size > 100:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="O tamanho da página deve estar entre 1 e 100.",
        )

    validate_history_filters(
        db=db,
        customer_id=customer_id,
        equipment_id=equipment_id,
        completed_from=completed_from,
        completed_until=completed_until,
    )

    items, total = list_maintenance_history(
        db=db,
        page=page,
        page_size=page_size,
        customer_id=customer_id,
        equipment_id=equipment_id,
        completed_from=completed_from,
        completed_until=completed_until,
        search=search,
    )

    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": ceil(total / page_size) if total else 0,
    }
