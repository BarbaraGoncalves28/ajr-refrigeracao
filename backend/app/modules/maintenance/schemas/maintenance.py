
from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class MaintenanceWorkOrderItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    description: str
    item_type: str
    quantity: Decimal
    unit_price: Decimal


class MaintenanceHistoryItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    order_number: str
    customer_id: UUID
    equipment_id: UUID
    service_description: str
    diagnosis: str | None
    performed_services: str | None
    technical_notes: str | None
    started_at: datetime | None
    completed_at: datetime
    next_maintenance_at: datetime | None
    items: list[MaintenanceWorkOrderItemResponse] = []


class MaintenanceHistoryListResponse(BaseModel):
    items: list[MaintenanceHistoryItem]
    total: int
    page: int
    page_size: int
    pages: int
