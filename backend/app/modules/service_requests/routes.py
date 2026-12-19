from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.connection import get_db
from app.modules.service_requests.schemas import (
    ServiceRequestCustomerUpdate,
    ServiceRequestListResponse,
    ServiceRequestNotesUpdate,
    ServiceRequestPublicCreate,
    ServiceRequestPublicResponse,
    ServiceRequestResponse,
    ServiceRequestStatusUpdate,
)
from app.modules.service_requests.services import (
    associate_request_customer,
    create_public_service_request,
    get_service_request,
    list_requests,
    update_request_notes,
    update_request_status,
)

public_router = APIRouter(
    prefix="/service-requests",
    tags=["Public Service Requests"],
)

admin_router = APIRouter(
    prefix="/service-requests",
    tags=["Service Requests"],
    dependencies=[Depends(get_current_user)],
)

@public_router.post(
    "",
    response_model=ServiceRequestPublicResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_public_service_request_route(
    data: ServiceRequestPublicCreate,
    db: Session = Depends(get_db),
):
    return create_public_service_request(db, data)

@admin_router.get(
    "",
    response_model=ServiceRequestListResponse,
)
def list_service_requests_route(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    search: str | None = Query(default=None, min_length=1),
    request_status: str | None = Query(
        default=None,
        alias="status",
    ),
    customer_id: UUID | None = Query(default=None),
    db: Session = Depends(get_db),
):
    return list_requests(
        db=db,
        page=page,
        page_size=page_size,
        search=search,
        request_status=request_status,
        customer_id=customer_id,
    )

@admin_router.get(
    "/{request_id}",
    response_model=ServiceRequestResponse,
)
def get_service_request_route(
    request_id: UUID,
    db: Session = Depends(get_db),
):
    return get_service_request(db, request_id)

@admin_router.patch(
    "/{request_id}/status",
    response_model=ServiceRequestResponse,
)
def update_service_request_status_route(
    request_id: UUID,
    data: ServiceRequestStatusUpdate,
    db: Session = Depends(get_db),
):
    return update_request_status(
        db,
        request_id,
        data.status,
    )

@admin_router.patch(
    "/{request_id}/notes",
    response_model=ServiceRequestResponse,
)
def update_service_request_notes_route(
    request_id: UUID,
    data: ServiceRequestNotesUpdate,
    db: Session = Depends(get_db),
):
    return update_request_notes(
        db,
        request_id,
        data.internal_notes,
    )

@admin_router.patch(
    "/{request_id}/customer",
    response_model=ServiceRequestResponse,
)
def associate_service_request_customer_route(
    request_id: UUID,
    data: ServiceRequestCustomerUpdate,
    db: Session = Depends(get_db),
):
    return associate_request_customer(
        db,
        request_id,
        data.customer_id,
    )
