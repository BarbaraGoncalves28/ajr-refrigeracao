
from datetime import datetime
from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.modules.work_orders.models.work_order import WorkOrder


def get_maintenance_by_id(
    db: Session,
    work_order_id: UUID,
) -> WorkOrder | None:
    statement = (
        select(WorkOrder)
        .options(selectinload(WorkOrder.items))
        .where(
            WorkOrder.id == work_order_id,
            WorkOrder.status == "completed",
            WorkOrder.equipment_id.is_not(None),
            WorkOrder.completed_at.is_not(None),
        )
    )

    return db.scalars(statement).first()


def list_maintenance_history(
    db: Session,
    page: int = 1,
    page_size: int = 10,
    customer_id: UUID | None = None,
    equipment_id: UUID | None = None,
    completed_from: datetime | None = None,
    completed_until: datetime | None = None,
    search: str | None = None,
) -> tuple[list[WorkOrder], int]:
    statement = select(WorkOrder).where(
        WorkOrder.status == "completed",
        WorkOrder.equipment_id.is_not(None),
        WorkOrder.completed_at.is_not(None),
    )

    if customer_id is not None:
        statement = statement.where(
            WorkOrder.customer_id == customer_id
        )

    if equipment_id is not None:
        statement = statement.where(
            WorkOrder.equipment_id == equipment_id
        )

    if completed_from is not None:
        statement = statement.where(
            WorkOrder.completed_at >= completed_from
        )

    if completed_until is not None:
        statement = statement.where(
            WorkOrder.completed_at <= completed_until
        )

    if search:
        search_term = f"%{search.strip()}%"
        statement = statement.where(
            or_(
                WorkOrder.order_number.ilike(search_term),
                WorkOrder.service_description.ilike(search_term),
                WorkOrder.diagnosis.ilike(search_term),
                WorkOrder.performed_services.ilike(search_term),
            )
        )

    count_statement = select(func.count()).select_from(
        statement.order_by(None).subquery()
    )
    total = db.scalar(count_statement) or 0

    statement = (
        statement
        .options(selectinload(WorkOrder.items))
        .order_by(
            WorkOrder.completed_at.desc(),
            WorkOrder.created_at.desc(),
        )
        .offset((page - 1) * page_size)
        .limit(page_size)
    )

    items = list(db.scalars(statement).all())

    return items, total
