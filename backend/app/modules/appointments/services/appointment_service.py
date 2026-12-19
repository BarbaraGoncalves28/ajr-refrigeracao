
from datetime import datetime
from math import ceil
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modules.appointments.models.appointment import Appointment
from app.modules.appointments.repositories.appointment_repository import (
    create_appointment,
    get_appointment_by_id,
    get_appointments_for_work_order,
    has_appointment_conflict,
    list_appointments,
    update_appointment,
)
from app.modules.appointments.schemas.appointment import (
    AppointmentCreate,
    AppointmentReschedule,
    AppointmentUpdate,
)
from app.modules.customers.models.customer import Customer
from app.modules.work_orders.models.work_order import WorkOrder

VALID_APPOINTMENT_STATUSES = {
    "scheduled",
    "completed",
    "cancelled",
    "rescheduled",
}

def validate_timezone(value: datetime, field_name: str) -> None:
    if value.tzinfo is None or value.utcoffset() is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{field_name} deve conter informação de fuso horário.",
        )

def get_appointment_or_404(
    db: Session,
    appointment_id: UUID,
) -> Appointment:
    appointment = get_appointment_by_id(db, appointment_id)

    if not appointment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agendamento não encontrado.",
        )

    return appointment

def get_active_customer_or_404(
    db: Session,
    customer_id: UUID,
) -> Customer:
    customer = db.get(Customer, customer_id)

    if not customer or not customer.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cliente não encontrado ou inativo.",
        )

    return customer

def get_schedulable_work_order(
    db: Session,
    work_order_id: UUID,
    customer_id: UUID,
) -> WorkOrder:
    work_order = db.get(WorkOrder, work_order_id)

    if not work_order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ordem de serviço não encontrada.",
        )

    if work_order.customer_id != customer_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A ordem de serviço não pertence ao cliente informado.",
        )

    if work_order.status in {"completed", "cancelled"}:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não é possível agendar uma ordem de serviço encerrada.",
        )

    return work_order

def validate_available_period(
    db: Session,
    starts_at: datetime,
    ends_at: datetime,
    exclude_appointment_id: UUID | None = None,
) -> None:
    validate_timezone(starts_at, "O início do agendamento")
    validate_timezone(ends_at, "O término do agendamento")

    if ends_at <= starts_at:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="O término deve ser posterior ao início do agendamento.",
        )

    if has_appointment_conflict(
        db,
        starts_at,
        ends_at,
        exclude_appointment_id,
    ):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Já existe um agendamento nesse intervalo de horário.",
        )

def create_appointment_service(
    db: Session,
    data: AppointmentCreate,
) -> Appointment:
    get_active_customer_or_404(db, data.customer_id)

    work_order = get_schedulable_work_order(
        db,
        data.work_order_id,
        data.customer_id,
    )

    validate_available_period(
        db,
        data.starts_at,
        data.ends_at,
    )

    appointment = Appointment(
        work_order_id=work_order.id,
        customer_id=data.customer_id,
        starts_at=data.starts_at,
        ends_at=data.ends_at,
        status="scheduled",
        service_address=data.service_address,
        notes=data.notes,
    )

    try:
        create_appointment(db, appointment)

        if work_order.status == "open":
            work_order.status = "scheduled"

        db.commit()

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não foi possível criar o agendamento.",
        )

    return get_appointment_or_404(db, appointment.id)

def list_appointment_service(
    db: Session,
    page: int = 1,
    page_size: int = 10,
    appointment_status: str | None = None,
    customer_id: UUID | None = None,
    work_order_id: UUID | None = None,
    starts_from: datetime | None = None,
    starts_until: datetime | None = None,
    search: str | None = None,
) -> dict:
    if page < 1 or page_size < 1 or page_size > 100:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Parâmetros de paginação inválidos.",
        )

    if appointment_status and appointment_status not in VALID_APPOINTMENT_STATUSES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Status de agendamento inválido.",
        )

    if starts_from:
        validate_timezone(starts_from, "A data inicial")

    if starts_until:
        validate_timezone(starts_until, "A data final")

    if starts_from and starts_until and starts_until < starts_from:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A data final não pode ser anterior à data inicial.",
        )

    if customer_id:
        get_active_customer_or_404(db, customer_id)

    appointments, total = list_appointments(
        db=db,
        page=page,
        page_size=page_size,
        appointment_status=appointment_status,
        customer_id=customer_id,
        work_order_id=work_order_id,
        starts_from=starts_from,
        starts_until=starts_until,
        search=search,
    )

    return {
        "items": appointments,
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": ceil(total / page_size) if total else 0,
    }

def get_appointment_service(
    db: Session,
    appointment_id: UUID,
) -> Appointment:
    return get_appointment_or_404(db, appointment_id)

def update_appointment_service(
    db: Session,
    appointment_id: UUID,
    data: AppointmentUpdate,
) -> Appointment:
    appointment = get_appointment_or_404(db, appointment_id)

    if appointment.status != "scheduled":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Somente agendamentos ativos podem ser editados.",
        )

    values = data.model_dump(exclude_unset=True)

    if not values:
        return appointment

    try:
        update_appointment(db, appointment, values)
        db.commit()

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não foi possível atualizar o agendamento.",
        )

    return get_appointment_or_404(db, appointment_id)

def reschedule_appointment_service(
    db: Session,
    appointment_id: UUID,
    data: AppointmentReschedule,
) -> Appointment:
    appointment = get_appointment_or_404(db, appointment_id)

    if appointment.status != "scheduled":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Somente agendamentos ativos podem ser reagendados.",
        )

    get_active_customer_or_404(db, appointment.customer_id)

    work_order = get_schedulable_work_order(
        db,
        appointment.work_order_id,
        appointment.customer_id,
    )

    try:
        appointment.status = "rescheduled"
        db.flush()

        validate_available_period(
            db,
            data.starts_at,
            data.ends_at,
        )

        new_appointment = Appointment(
            work_order_id=appointment.work_order_id,
            customer_id=appointment.customer_id,
            starts_at=data.starts_at,
            ends_at=data.ends_at,
            status="scheduled",
            service_address=(
                data.service_address or appointment.service_address
            ),
            notes=(
                data.notes
                if "notes" in data.model_fields_set
                else appointment.notes
            ),
        )

        create_appointment(db, new_appointment)

        if work_order.status == "open":
            work_order.status = "scheduled"

        db.commit()

    except HTTPException:
        db: rollback()
        raise

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não foi possível reagendar para esse horário.",
        )

    return get_appointment_or_404(db, new_appointment.id)

def update_appointment_status_service(
    db: Session,
    appointment_id: UUID,
    new_status: str,
) -> Appointment:
    appointment = get_appointment_or_404(db, appointment_id)

    if appointment.status != "scheduled":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Somente agendamentos ativos podem ser concluídos ou cancelados.",
        )

    if new_status not in {"completed", "cancelled"}:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Status de atualização inválido.",
        )

    appointment.status = new_status

    try:
        db.commit()

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não foi possível atualizar o status do agendamento.",
        )

    return get_appointment_or_404(db, appointment_id)