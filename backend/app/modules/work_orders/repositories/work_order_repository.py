
from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.modules.work_orders.models.work_order import (
    WorkOrder,
    WorkOrderItem,
)


def get_work_order_by_id(
    db: Session,
    work_order_id: UUID,
) -> WorkOrder | None:
    statement = (
        select(WorkOrder)
        .options(
            selectinload(WorkOrder.customer),
            selectinload(WorkOrder.equipment),
            selectinload(WorkOrder.quote),
            selectinload(WorkOrder.items),
        )
        .where(WorkOrder.id == work_order_id)
    )

    return db.scalars(statement).first()


def get_work_order_by_number(
    db: Session,
    order_number: str,
) -> WorkOrder | None:
    statement = select(WorkOrder).where(
        WorkOrder.order_number == order_number
    )

    return db.scalars(statement).first()


def get_work_order_by_quote_id(
    db: Session,
    quote_id: UUID,
) -> WorkOrder | None:
    statement = select(WorkOrder).where(
        WorkOrder.quote_id == quote_id
    )

    return db.scalars(statement).first()


def create_work_order(
    db: Session,
    work_order: WorkOrder,
) -> WorkOrder:
    db.add(work_order)
    db.flush()
    return work_order


def create_work_order_item(
    db: Session,
    item: WorkOrderItem,
) -> WorkOrderItem:
    db.add(item)
    db.flush()
    return item


def list_work_orders(
    db: Session,
    page: int = 1,
    page_size: int = 10,
    search: str | None = None,
    status: str | None = None,
    customer_id: UUID | None = None,
    equipment_id: UUID | None = None,
) -> tuple[list[WorkOrder], int]:
    statement = select(WorkOrder)

    if search:
        search_term = f"%{search.strip()}%"
        statement = statement.where(
            or_(
                WorkOrder.order_number.ilike(search_term),
                WorkOrder.service_description.ilike(search_term),
            )
        )

    if status:
        statement = statement.where(WorkOrder.status == status)

    if customer_id:
        statement = statement.where(
            WorkOrder.customer_id == customer_id
        )

    if equipment_id:
        statement = statement.where(
            WorkOrder.equipment_id == equipment_id
        )

    count_statement = (
        select(func.count())
        .select_from(statement.subquery())
    )

    total = db.scalar(count_statement) or 0

    statement = (
        statement
        .options(
            selectinload(WorkOrder.customer),
            selectinload(WorkOrder.equipment),
            selectinload(WorkOrder.items),
        )
        .order_by(WorkOrder.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )

    work_orders = db.scalars(statement).all()

    return work_orders, total


def update_work_order(
    db: Session,
    work_order: WorkOrder,
    values: dict,
) -> WorkOrder:
    for field, value in values.items():
        setattr(work_order, field, value)

    db.flush()
    return work_order


def replace_work_order_items(
    db: Session,
    work_order: WorkOrder,
    items: list[WorkOrderItem],
) -> None:
    work_order.items.clear()
    db.flush()

    work_order.items.extend(items)
    db.flush()
