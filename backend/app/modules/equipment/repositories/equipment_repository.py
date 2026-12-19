from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.modules.customers.models.customer import Customer
from app.modules.equipment.models.equipment import Equipment
from app.modules.equipment.models.equipment_type import EquipmentType


def get_equipment_by_id(
    db: Session,
    equipment_id: UUID,
):
    statement = (
        select(Equipment)
        .options(
            joinedload(Equipment.customer),
            joinedload(Equipment.equipment_type),
            joinedload(Equipment.address),
        )
        .where(Equipment.id == equipment_id)
    )

    return db.scalar(statement)


def get_equipment_by_serial(
    db: Session,
    customer_id: UUID,
    serial_number: str,
    exclude_id: UUID | None = None,
):
    statement = select(Equipment).where(
        Equipment.customer_id == customer_id,
        Equipment.serial_number == serial_number,
    )

    if exclude_id is not None:
        statement = statement.where(
            Equipment.id != exclude_id
        )

    return db.scalar(statement)


def create_equipment(
    db: Session,
    data: dict,
):
    equipment = Equipment(**data)
    db.add(equipment)
    db.flush()

    return equipment


def list_equipment(
    db: Session,
    page: int = 1,
    page_size: int = 10,
    search: str | None = None,
    customer_id: UUID | None = None,
    equipment_type_id: UUID | None = None,
    is_active: bool | None = True,
):
    filters = []

    if customer_id is not None:
        filters.append(
            Equipment.customer_id == customer_id
        )

    if equipment_type_id is not None:
        filters.append(
            Equipment.equipment_type_id == equipment_type_id
        )

    if is_active is not None:
        filters.append(
            Equipment.is_active == is_active
        )

    if search:
        search_term = f"%{search.strip()}%"

        filters.append(
            or_(
                Equipment.brand.ilike(search_term),
                Equipment.model.ilike(search_term),
                Equipment.serial_number.ilike(search_term),
                Equipment.customer.has(
                    Customer.name.ilike(search_term)
                ),
                Equipment.equipment_type.has(
                    EquipmentType.name.ilike(search_term)
                ),
            )
        )

    total_statement = (
        select(func.count())
        .select_from(Equipment)
        .where(*filters)
    )

    total = db.scalar(total_statement) or 0

    statement = (
        select(Equipment)
        .options(
            joinedload(Equipment.customer),
            joinedload(Equipment.equipment_type),
            joinedload(Equipment.address),
        )
        .where(*filters)
        .order_by(Equipment.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )

    items = list(db.scalars(statement).all())

    return items, total


def update_equipment(
    db: Session,
    equipment: Equipment,
    data: dict,
):
    for field, value in data.items():
        setattr(equipment, field, value)

    db.flush()
    return equipment


def deactivate_equipment(
    db: Session,
    equipment: Equipment,
):
    equipment.is_active = False
    db.flush()

    return equipment


def activate_equipment(
    db: Session,
    equipment: Equipment,
):
    equipment.is_active = True
    db.flush()

    return equipment
