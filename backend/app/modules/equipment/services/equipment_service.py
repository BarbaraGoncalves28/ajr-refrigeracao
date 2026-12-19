from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modules.customers.repositories.customer_repository import (
    get_address_by_id,
)
from app.modules.customers.services.customer_service import (
    get_customer_or_404,
)
from app.modules.equipment.repositories.equipment_repository import (
    activate_equipment as repository_activate_equipment,
    create_equipment as repository_create_equipment,
    deactivate_equipment as repository_deactivate_equipment,
    get_equipment_by_id,
    get_equipment_by_serial,
    list_equipment as repository_list_equipment,
    update_equipment as repository_update_equipment,
)
from app.modules.equipment.services.equipment_type_service import (
    get_equipment_type_or_404,
)
from app.modules.equipment.schemas.equipment import (
    EquipmentCreate,
    EquipmentUpdate,
)

def get_equipment_or_404(
    db: Session,
    equipment_id: UUID,
    active_only: bool = True,
):
    equipment = get_equipment_by_id(db, equipment_id)

    if equipment is None or (
        active_only and not equipment.is_active
    ):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Equipamento não encontrado.",
        )

    return equipment

def validate_equipment_relationships(
    db: Session,
    customer_id: UUID,
    equipment_type_id: UUID,
    address_id: UUID | None,
):
    get_customer_or_404(db, customer_id)
    get_equipment_type_or_404(db, equipment_type_id)

    if address_id is not None:
        address = get_address_by_id(
            db,
            address_id,
            customer_id,
        )

        if address is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="O endereço informado não pertence ao cliente selecionado.",
            )

def normalize_equipment_data(data: dict):
    for field in (
        "brand",
        "model",
        "serial_number",
        "refrigerant",
        "location_description",
    ):
        if field in data and data[field] is not None:
            data[field] = data[field].strip() or None

    if "notes" in data and data["notes"] is not None:
        data["notes"] = data["notes"].strip() or None

    return data

def ensure_unique_serial(
    db: Session,
    customer_id: UUID,
    serial_number: str | None,
    exclude_id: UUID | None = None,
):
    if not serial_number:
        return

    existing = get_equipment_by_serial(
        db,
        customer_id,
        serial_number,
        exclude_id,
    )

    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Já existe um equipamento desse cliente com esse número de série.",
        )

def create_equipment(
    db: Session,
    data: EquipmentCreate,
):
    values = normalize_equipment_data(data.model_dump())

    validate_equipment_relationships(
        db,
        values["customer_id"],
        values["equipment_type_id"],
        values["address_id"],
    )

    ensure_unique_serial(
        db,
        values["customer_id"],
        values["serial_number"],
    )

    try:
        equipment = repository_create_equipment(db, values)
        equipment_id = equipment.id
        db.commit()

        return get_equipment_by_id(db, equipment_id)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não foi possível cadastrar o equipamento. Verifique os dados e os relacionamentos informados.",
        )

def list_equipment(
    db: Session,
    page: int = 1,
    page_size: int = 10,
    search: str | None = None,
    customer_id: UUID | None = None,
    equipment_type_id: UUID | None = None,
    is_active: bool | None = True,
):
    if page < 1 or page_size < 1 or page_size > 100:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Parâmetros de paginação inválidos.",
        )

    items, total = repository_list_equipment(
        db=db,
        page=page,
        page_size=page_size,
        search=search,
        customer_id=customer_id,
        equipment_type_id=equipment_type_id,
        is_active=is_active,
    )

    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": (total + page_size - 1) // page_size,
    }

def get_equipment(
    db: Session,
    equipment_id: UUID,
):
    return get_equipment_or_404(db, equipment_id)

def update_equipment(
    db: Session,
    equipment_id: UUID,
    data: EquipmentUpdate,
):
    equipment = get_equipment_or_404(db, equipment_id)

    values = normalize_equipment_data(
        data.model_dump(exclude_unset=True)
    )

    customer_id = values.get(
        "customer_id",
        equipment.customer_id,
    )
    equipment_type_id = values.get(
        "equipment_type_id",
        equipment.equipment_type_id,
    )
    address_id = values.get(
        "address_id",
        equipment.address_id,
    )

    if "customer_id" in values and values["customer_id"] is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="O cliente do equipamento não pode ser nulo.",
        )

    if (
        "equipment_type_id" in values
        and values["equipment_type_id"] is None
    ):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="O tipo do equipamento não pode ser nulo.",
        )

    validate_equipment_relationships(
        db,
        customer_id,
        equipment_type_id,
        address_id,
    )

    ensure_unique_serial(
        db,
        customer_id,
        values.get("serial_number", equipment.serial_number),
        exclude_id=equipment_id,
    )

    try:
        repository_update_equipment(
            db,
            equipment,
            values,
        )
        db.commit()

        return get_equipment_by_id(db, equipment_id)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não foi possível atualizar o equipamento. Verifique os dados informados.",
        )

def deactivate_equipment(
    db: Session,
    equipment_id: UUID,
):
    equipment = get_equipment_or_404(db, equipment_id)

    try:
        repository_deactivate_equipment(db, equipment)
        db.commit()

        return get_equipment_by_id(db, equipment_id)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não foi possível desativar o equipamento.",
        )

def activate_equipment(
    db: Session,
    equipment_id: UUID,
):
    equipment = get_equipment_or_404(
        db,
        equipment_id,
        active_only=False,
    )

    try:
        get_customer_or_404(db, equipment.customer_id)

        repository_activate_equipment(db, equipment)
        db.commit()

        return get_equipment_by_id(db, equipment_id)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não foi possível ativar o equipamento.",
        )