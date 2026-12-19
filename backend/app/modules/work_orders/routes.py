
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.connection import get_db
from app.modules.work_orders.schemas.work_order import (
    WorkOrderCreate,
    WorkOrderExecutionUpdate,
    WorkOrderListResponse,
    WorkOrderResponse,
    WorkOrderStatusUpdate,
    WorkOrderUpdate,
)
from app.modules.work_orders.services.work_order_service import (
    create_work_order_service,
    get_work_order_service,
    list_work_order_service,
    update_work_order_execution_service,
    update_work_order_service,
    update_work_order_status_service,
)


router = APIRouter(
    prefix="/work-orders",
    tags=["Ordens de Serviço"],
    dependencies=[Depends(get_current_user)],
)


@router.post(
    "",
    response_model=WorkOrderResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_work_order(
    data: WorkOrderCreate,
    db: Session = Depends(get_db),
):
    return create_work_order_service(db, data)


@router.get(
    "",
    response_model=WorkOrderListResponse,
)
def list_work_orders(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    search: str | None = None,
    work_order_status: str | None = Query(default=None, alias="status"),
    customer_id: UUID | None = None,
    equipment_id: UUID | None = None,
    db: Session = Depends(get_db),
):
    return list_work_order_service(
        db=db,
        page=page,
        page_size=page_size,
        search=search,
        work_order_status=work_order_status,
        customer_id=customer_id,
        equipment_id=equipment_id,
    )


@router.get(
    "/{work_order_id}",
    response_model=WorkOrderResponse,
)
def get_work_order(
    work_order_id: UUID,
    db: Session = Depends(get_db),
):
    return get_work_order_service(db, work_order_id)


@router.patch(
    "/{work_order_id}",
    response_model=WorkOrderResponse,
)
def update_work_order(
    work_order_id: UUID,
    data: WorkOrderUpdate,
    db: Session = Depends(get_db),
):
    return update_work_order_service(db, work_order_id, data)


@router.patch(
    "/{work_order_id}/execution",
    response_model=WorkOrderResponse,
)
def update_work_order_execution(
    work_order_id: UUID,
    data: WorkOrderExecutionUpdate,
    db: Session = Depends(get_db),
):
    return update_work_order_execution_service(
        db,
        work_order_id,
        data,
    )


@router.patch(
    "/{work_order_id}/status",
    response_model=WorkOrderResponse,
)
def update_work_order_status(
    work_order_id: UUID,
    data: WorkOrderStatusUpdate,
    db: Session = Depends(get_db),
):
    return update_work_order_status_service(
        db,
        work_order_id,
        data.status,
    )
