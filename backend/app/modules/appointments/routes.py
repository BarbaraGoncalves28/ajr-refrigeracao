
from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.connection import get_db
from app.modules.appointments.schemas.appointment import (
    AppointmentCreate,
    AppointmentListResponse,
    AppointmentResponse,
    AppointmentReschedule,
    AppointmentStatusUpdate,
    AppointmentUpdate,
)
from app.modules.appointments.services.appointment_service import (
    create_appointment_service,
    get_appointment_service,
    list_appointment_service,
    reschedule_appointment_service,
    update_appointment_service,
    update_appointment_status_service,
)

router = APIRouter(
    prefix="/appointments",
    tags=["Appointments"],
    dependencies=[Depends(get_current_user)],
)


@router.post(
    "",
    response_model=AppointmentResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_appointment(
    data: AppointmentCreate,
    db: Session = Depends(get_db),
):
    return create_appointment_service(db, data)


@router.get(
    "",
    response_model=AppointmentListResponse,
)
def list_appointments(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    appointment_status: str | None = Query(default=None, alias="status"),
    customer_id: UUID | None = None,
    work_order_id: UUID | None = None,
    starts_from: datetime | None = None,
    starts_until: datetime | None = None,
    search: str | None = Query(default=None, max_length=200),
    db: Session = Depends(get_db),
):
    return list_appointment_service(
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


@router.get(
    "/{appointment_id}",
    response_model=AppointmentResponse,
)
def get_appointment(
    appointment_id: UUID,
    db: Session = Depends(get_db),
):
    return get_appointment_service(db, appointment_id)


@router.patch(
    "/{appointment_id}",
    response_model=AppointmentResponse,
)
def update_appointment(
    appointment_id: UUID,
    data: AppointmentUpdate,
    db: Session = Depends(get_db),
):
    return update_appointment_service(
        db,
        appointment_id,
        data,
    )


@router.post(
    "/{appointment_id}/reschedule",
    response_model=AppointmentResponse,
    status_code=status.HTTP_201_CREATED,
)
def reschedule_appointment(
    appointment_id: UUID,
    data: AppointmentReschedule,
    db: Session = Depends(get_db),
):
    return reschedule_appointment_service(
        db,
        appointment_id,
        data,
    )


@router.patch(
    "/{appointment_id}/status",
    response_model=AppointmentResponse,
)
def update_appointment_status(
    appointment_id: UUID,
    data: AppointmentStatusUpdate,
    db: Session = Depends(get_db),
):
    return update_appointment_status_service(
        db,
        appointment_id,
        data.status,
    )
