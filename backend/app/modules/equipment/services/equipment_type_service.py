from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modules.equipment.repositories.equipment_type_repository import (
    create_equipment_type as repository_create_equipment_type,
    get_equipment_type_by_id,
    get_equipment_type_by_name,
    list_equipment_types as repository_list_equipment_types,
    update_equipment_type as repository_update_equipment_type,
)
from app.modules.equipment.schemas.equipment_type import (
    EquipmentTypeCreate,
    EquipmentTypeUpdate,
)


def get_equipment_type_or_404(
    db: Session,
    equipment_type_id: UUID,
):
    equipment_type = get_equipment_type_by_id(
        db,
        equipment_type_id,
    )

    if equipment_type is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tipo de equipamento não encontrado.",
        )

    return equipment_type


def list_equipment_types(db: Session):
    return repository_list_equipment_types(db)


def create_equipment_type(
    db: Session,
    data: EquipmentTypeCreate,
):
    values = data.model_dump()
    values["name"] = values["name"].strip()

    if get_equipment_type_by_name(db, values["name"]):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Já existe um tipo de equipamento com esse nome.",
        )

    try:
        equipment_type = repository_create_equipment_type(
            db,
            values,
        )
        db.commit()

        return get_equipment_type_by_id(
            db,
            equipment_type.id,
        )

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não foi possível cadastrar o tipo de equipamento.",
        )


def update_equipment_type(
    db: Session,
    equipment_type_id: UUID,
    data: EquipmentTypeUpdate,
):
    equipment_type = get_equipment_type_or_404(
        db,
        equipment_type_id,
    )

    values = data.model_dump(exclude_unset=True)

    if "name" in values:
        if values["name"] is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="O nome do tipo de equipamento não pode ser nulo.",
            )

        values["name"] = values["name"].strip()

        if not values["name"]:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="O nome do tipo de equipamento é obrigatório.",
            )

        existing = get_equipment_type_by_name(
            db,
            values["name"],
            exclude_id=equipment_type_id,
        )

        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Já existe um tipo de equipamento com esse nome.",
            )

    try:
        repository_update_equipment_type(
            db,
            equipment_type,
            values,
        )
        db.commit()

        return get_equipment_type_by_id(
            db,
            equipment_type_id,
        )

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não foi possível atualizar o tipo de equipamento.",
        )