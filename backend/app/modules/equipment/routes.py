from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.connection import get_db
from app.modules.equipment.schemas import (
    EquipmentCreate,
    EquipmentListResponse,
    EquipmentResponse,
    EquipmentTypeCreate,
    EquipmentTypeResponse,
    EquipmentTypeUpdate,
    EquipmentUpdate,
)
from app.modules.equipment.services import (
    activate_equipment,
    create_equipment,
    create_equipment_type,
    deactivate_equipment,
    get_equipment,
    list_equipment,
    list_equipment_types,
    update_equipment,
    update_equipment_type,
)

router = APIRouter(
    prefix="/equipment",
    tags=["Equipment"],
    dependencies=[Depends(get_current_user)],
)

# ---------------------------------------------------------
# EQUIPMENT TYPES
# Estas rotas precisam vir antes de /{equipment_id}.
# ---------------------------------------------------------

@router.get(
    "/types",
    response_model=list[EquipmentTypeResponse],
)
def list_equipment_types_route(
    db: Session = Depends(get_db),
):
    return list_equipment_types(db)

@router.post(
    "/types",
    response_model=EquipmentTypeResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_equipment_type_route(
    data: EquipmentTypeCreate,
    db: Session = Depends(get_db),
):
    return create_equipment_type(db, data)

@router.patch(
    "/types/{equipment_type_id}",
    response_model=EquipmentTypeResponse,
)
def update_equipment_type_route(
    equipment_type_id: UUID,
    data: EquipmentTypeUpdate,
    db: Session = Depends(get_db),
):
    return update_equipment_type(
        db,
        equipment_type_id,
        data,
    )

# ---------------------------------------------------------
# EQUIPMENT
# ---------------------------------------------------------

@router.post(
    "",
    response_model=EquipmentResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_equipment_route(
    data: EquipmentCreate,
    db: Session = Depends(get_db),
):
    return create_equipment(db, data)

@router.get(
    "",
    response_model=EquipmentListResponse,
)
def list_equipment_route(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    search: str | None = Query(default=None, min_length=1),
    customer_id: UUID | None = Query(default=None),
    equipment_type_id: UUID | None = Query(default=None),
    is_active: bool | None = Query(default=True),
    db: Session = Depends(get_db),
):
    return list_equipment(
        db=db,
        page=page,
        page_size=page_size,
        search=search,
        customer_id=customer_id,
        equipment_type_id=equipment_type_id,
        is_active=is_active,
    )

@router.get(
    "/{equipment_id}",
    response_model=EquipmentResponse,
)
def get_equipment_route(
    equipment_id: UUID,
    db: Session = Depends(get_db),
):
    return get_equipment(db, equipment_id)

@router.patch(
    "/{equipment_id}",
    response_model=EquipmentResponse,
)
def update_equipment_route(
    equipment_id: UUID,
    data: EquipmentUpdate,
    db: Session = Depends(get_db),
):
    return update_equipment(db, equipment_id, data)

@router.patch(
    "/{equipment_id}/activate",
    response_model=EquipmentResponse,
)
def activate_equipment_route(
    equipment_id: UUID,
    db: Session = Depends(get_db),
):
    return activate_equipment(db, equipment_id)

@router.patch(
    "/{equipment_id}/deactivate",
    response_model=EquipmentResponse,
)
def deactivate_equipment_route(
    equipment_id: UUID,
    db: Session = Depends(get_db),
):
    return deactivate_equipment(db, equipment_id)