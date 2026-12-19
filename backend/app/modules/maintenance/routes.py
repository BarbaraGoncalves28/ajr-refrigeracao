
from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.connection import get_db
from app.modules.maintenance.schemas.maintenance import (
    MaintenanceHistoryItem,
    MaintenanceHistoryListResponse,
)
from app.modules.maintenance.services.maintenance_service import (
    get_maintenance_history_service,
    list_maintenance_history_service,
)

router = APIRouter(
    prefix="/maintenance",
    tags=["Maintenance"],
    dependencies=[Depends(get_current_user)],
)


@router.get(
    "",
    response_model=MaintenanceHistoryListResponse,
)
def list_maintenance_history(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    customer_id: UUID | None = None,
    equipment_id: UUID | None = None,
    completed_from: datetime | None = None,
    completed_until: datetime | None = None,
    search: str | None = Query(default=None, max_length=200),
    db: Session = Depends(get_db),
):
    return list_maintenance_history_service(
        db=db,
        page=page,
        page_size=page_size,
        customer_id=customer_id,
        equipment_id=equipment_id,
        completed_from=completed_from,
        completed_until=completed_until,
        search=search,
    )


@router.get(
    "/{work_order_id}",
    response_model=MaintenanceHistoryItem,
)
def get_maintenance_history(
    work_order_id: UUID,
    db: Session = Depends(get_db),
):
    return get_maintenance_history_service(
        db=db,
        work_order_id=work_order_id,
    )
