
from datetime import datetime
from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.modules.appointments.models.appointment import Appointment


ACTIVE_STATUSES = ("scheduled",)


def get_appointment_by_id(
    db: Session,
    appointment_id: UUID,
) -> Appointment | None:
    statement = (
        select(Appointment)
        .options(
            selectinload(Appointment.customer),
            selectinload(Appointment.work_order),
        )
        .where(Appointment.id == appointment_id)
    )

    return db.scalars(statement).first()


def has_appointment_conflict(
    db: Session,
    starts_at: datetime,
    ends_at: datetime,
    exclude_appointment_id: UUID | None = None,
) -> bool:
    statement = select(Appointment.id).where(
        Appointment.status.in_(ACTIVE_STATUSES),
        Appointment.starts_at < ends_at,
        Appointment.ends_at > starts_at,
    )

    if exclude_appointment_id:
        statement = statement.where(
            Appointment.id != exclude_appointment_id
        )

    return db.scalar(statement.limit(1)) is not None


def create_appointment(
    db: Session,
    appointment: Appointment,
) -> Appointment:
    db.add(appointment)
    db.flush()
    return appointment


def list_appointments(
    db: Session,
    page: int = 1,
    page_size: int = 10,
    appointment_status: str | None = None,
    customer_id: UUID | None = None,
    work_order_id: UUID | None = None,
    starts_from: datetime | None = None,
    starts_until: datetime | None = None,
    search: str | None = None,
) -> tuple[list[Appointment], int]:
    statement = select(Appointment)

    if appointment_status:
        statement = statement.where(
            Appointment.status == appointment_status
        )

    if customer_id:
        statement = statement.where(
            Appointment.customer_id == customer_id
        )

    if work_order_id:
        statement = statement.where(
            Appointment.work_order_id == work_order_id
        )

    if starts_from:
        statement = statement.where(
            Appointment.starts_at >= starts_from
        )

    if starts_until:
        statement = statement.where(
            Appointment.starts_at <= starts_until
        )

    if search:
        search_term = f"%{search.strip()}%"
        statement = statement.where(
            Appointment.service_address.ilike(search_term)
        )

    count_statement = (
        select(func.count())
        .select_from(statement.subquery())
    )

    total = db.scalar(count_statement) or 0

    statement = (
        statement
        .options(
            selectinload(Appointment.customer),
            selectinload(Appointment.work_order),
        )
        .order_by(Appointment.starts_at.asc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )

    appointments = db.scalars(statement).all()

    return appointments, total


def update_appointment(
    db: Session,
    appointment: Appointment,
    values: dict,
) -> Appointment:
    for field, value in values.items():
        setattr(appointment, field, value)

    db.flush()
    return appointment


def get_appointments_for_work_order(
    db: Session,
    work_order_id: UUID,
) -> list[Appointment]:
    statement = (
        select(Appointment)
        .where(Appointment.work_order_id == work_order_id)
        .order_by(Appointment.starts_at.asc())
    )

    return list(db.scalars(statement).all())
