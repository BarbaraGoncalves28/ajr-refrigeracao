from datetime import datetime

from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from app.modules.appointments.models.appointment import Appointment
from app.modules.customers.models.customer import Customer
from app.modules.equipment.models.equipment import Equipment
from app.modules.quotes.models.quote import Quote
from app.modules.quotes.models.quote_item import QuoteItem
from app.modules.service_requests.models.service_request import ServiceRequest
from app.modules.work_orders.models.work_order import WorkOrder, WorkOrderItem


def _apply_date_filters(
    statement,
    date_field,
    date_from: datetime | None,
    date_until: datetime | None,
):
    if date_from is not None:
        statement = statement.where(date_field >= date_from)

    if date_until is not None:
        statement = statement.where(date_field <= date_until)

    return statement


def _count_by_status(
    db: Session,
    model,
    date_field,
    date_from: datetime | None = None,
    date_until: datetime | None = None,
    extra_conditions: tuple = (),
) -> list[dict]:
    statement = (
        select(
            model.status.label("status"),
            func.count(model.id).label("count"),
        )
        .where(*extra_conditions)
        .group_by(model.status)
        .order_by(model.status)
    )

    statement = _apply_date_filters(
        statement,
        date_field,
        date_from,
        date_until,
    )

    rows = db.execute(statement).all()

    return [
        {"status": row.status, "count": row.count}
        for row in rows
    ]


def _count_by_period(
    db: Session,
    model,
    date_field,
    date_from: datetime | None = None,
    date_until: datetime | None = None,
    extra_conditions: tuple = (),
) -> list[dict]:
    month = func.date_trunc("month", date_field)

    statement = (
        select(
            func.to_char(month, "YYYY-MM").label("period"),
            func.count(model.id).label("count"),
        )
        .where(
            date_field.is_not(None),
            *extra_conditions,
        )
        .group_by(month)
        .order_by(month)
    )

    statement = _apply_date_filters(
        statement,
        date_field,
        date_from,
        date_until,
    )

    rows = db.execute(statement).all()

    return [
        {"period": row.period, "count": row.count}
        for row in rows
    ]


def get_overview_report(db: Session) -> dict:
    return {
        "total_customers": db.scalar(
            select(func.count(Customer.id))
        ) or 0,
        "active_customers": db.scalar(
            select(func.count(Customer.id)).where(
                Customer.is_active.is_(True)
            )
        ) or 0,
        "total_equipment": db.scalar(
            select(func.count(Equipment.id))
        ) or 0,
        "active_equipment": db.scalar(
            select(func.count(Equipment.id)).where(
                Equipment.is_active.is_(True)
            )
        ) or 0,
        "total_service_requests": db.scalar(
            select(func.count(ServiceRequest.id))
        ) or 0,
        "total_quotes": db.scalar(
            select(func.count(Quote.id))
        ) or 0,
        "total_work_orders": db.scalar(
            select(func.count(WorkOrder.id))
        ) or 0,
        "completed_work_orders": db.scalar(
            select(func.count(WorkOrder.id)).where(
                WorkOrder.status == "completed"
            )
        ) or 0,
        "scheduled_appointments": db.scalar(
            select(func.count(Appointment.id)).where(
                Appointment.status == "scheduled"
            )
        ) or 0,
    }


def get_work_order_report(
    db: Session,
    date_from: datetime | None = None,
    date_until: datetime | None = None,
) -> dict:
    item_totals = (
        select(
            WorkOrderItem.work_order_id.label("work_order_id"),
            func.sum(
                WorkOrderItem.quantity * WorkOrderItem.unit_price
            ).label("amount"),
        )
        .group_by(WorkOrderItem.work_order_id)
        .subquery()
    )

    statement = (
        select(
            func.count(WorkOrder.id).label("total"),
            func.coalesce(
                func.sum(item_totals.c.amount),
                0,
            ).label("total_value"),
            func.coalesce(
                func.sum(
                    case(
                        (
                            WorkOrder.status == "completed",
                            func.coalesce(item_totals.c.amount, 0),
                        ),
                        else_=0,
                    )
                ),
                0,
            ).label("completed_value"),
        )
        .outerjoin(
            item_totals,
            item_totals.c.work_order_id == WorkOrder.id,
        )
    )

    statement = _apply_date_filters(
        statement,
        WorkOrder.created_at,
        date_from,
        date_until,
    )

    totals = db.execute(statement).one()

    return {
        "total": totals.total,
        "total_value": totals.total_value,
        "completed_value": totals.completed_value,
        "by_status": _count_by_status(
            db,
            WorkOrder,
            WorkOrder.created_at,
            date_from,
            date_until,
        ),
        "by_period": _count_by_period(
            db,
            WorkOrder,
            WorkOrder.created_at,
            date_from,
            date_until,
        ),
    }


def get_quote_report(
    db: Session,
    date_from: datetime | None = None,
    date_until: datetime | None = None,
) -> dict:
    item_totals = (
        select(
            QuoteItem.quote_id.label("quote_id"),
            func.sum(
                QuoteItem.quantity * QuoteItem.unit_price
            ).label("amount"),
        )
        .group_by(QuoteItem.quote_id)
        .subquery()
    )

    statement = (
        select(
            func.count(Quote.id).label("total"),
            func.coalesce(
                func.sum(item_totals.c.amount),
                0,
            ).label("total_quoted_amount"),
            func.coalesce(
                func.sum(
                    case(
                        (
                            Quote.status == "approved",
                            func.coalesce(item_totals.c.amount, 0),
                        ),
                        else_=0,
                    )
                ),
                0,
            ).label("approved_quoted_amount"),
        )
        .outerjoin(
            item_totals,
            item_totals.c.quote_id == Quote.id,
        )
    )

    statement = _apply_date_filters(
        statement,
        Quote.created_at,
        date_from,
        date_until,
    )

    totals = db.execute(statement).one()

    return {
        "total": totals.total,
        "total_quoted_amount": totals.total_quoted_amount,
        "approved_quoted_amount": totals.approved_quoted_amount,
        "by_status": _count_by_status(
            db,
            Quote,
            Quote.created_at,
            date_from,
            date_until,
        ),
        "by_period": _count_by_period(
            db,
            Quote,
            Quote.created_at,
            date_from,
            date_until,
        ),
    }


def get_service_request_report(
    db: Session,
    date_from: datetime | None = None,
    date_until: datetime | None = None,
) -> dict:
    return {
        "total": db.scalar(
            _apply_date_filters(
                select(func.count(ServiceRequest.id)),
                ServiceRequest.created_at,
                date_from,
                date_until,
            )
        ) or 0,
        "by_status": _count_by_status(
            db,
            ServiceRequest,
            ServiceRequest.created_at,
            date_from,
            date_until,
        ),
        "by_period": _count_by_period(
            db,
            ServiceRequest,
            ServiceRequest.created_at,
            date_from,
            date_until,
        ),
    }


def get_maintenance_report(
    db: Session,
    date_from: datetime | None = None,
    date_until: datetime | None = None,
) -> dict:
    conditions = (
        WorkOrder.status == "completed",
        WorkOrder.equipment_id.is_not(None),
        WorkOrder.completed_at.is_not(None),
    )

    statement = select(
        func.count(WorkOrder.id)
    ).where(*conditions)

    statement = _apply_date_filters(
        statement,
        WorkOrder.completed_at,
        date_from,
        date_until,
    )

    return {
        "total_completed": db.scalar(statement) or 0,
        "by_period": _count_by_period(
            db,
            WorkOrder,
            WorkOrder.completed_at,
            date_from,
            date_until,
            conditions,
        ),
    }
