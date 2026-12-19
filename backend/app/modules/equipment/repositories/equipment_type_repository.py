from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.equipment.models.equipment_type import EquipmentType


def get_equipment_type_by_id(
    db: Session,
    equipment_type_id: UUID,
):
    return db.scalar(
        select(EquipmentType).where(
            EquipmentType.id == equipment_type_id
        )
    )


def get_equipment_type_by_name(
    db: Session,
    name: str,
    exclude_id: UUID | None = None,
):
    statement = select(EquipmentType).where(
        EquipmentType.name.ilike(name)
    )

    if exclude_id is not None:
        statement = statement.where(
            EquipmentType.id != exclude_id
        )

    return db.scalar(statement)


def list_equipment_types(db: Session):
    statement = select(EquipmentType).order_by(
        EquipmentType.name.asc()
    )

    return list(db.scalars(statement).all())


def create_equipment_type(db: Session, data: dict):
    equipment_type = EquipmentType(**data)
    db.add(equipment_type)
    db.flush()

    return equipment_type


def update_equipment_type(
    db: Session,
    equipment_type: EquipmentType,
    data: dict,
):
    for field, value in data.items():
        setattr(equipment_type, field, value)

    db.flush()
    return equipment_type
