
from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    computed_field,
    field_validator,
)


class WorkOrderItemCreate(BaseModel):
    service_catalog_id: UUID | None = None
    description: str = Field(min_length=2, max_length=255)
    item_type: str = Field(default="service", pattern="^(service|part|other)$")
    quantity: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    unit_price: Decimal = Field(ge=0, max_digits=12, decimal_places=2)

    @field_validator("description")
    @classmethod
    def normalize_description(cls, value: str) -> str:
        return value.strip()


class WorkOrderCreate(BaseModel):
    customer_id: UUID
    equipment_id: UUID | None = None
    quote_id: UUID | None = None
    service_description: str = Field(min_length=5)
    technical_notes: str | None = None
    items: list[WorkOrderItemCreate] = Field(default_factory=list)

    @field_validator("service_description")
    @classmethod
    def normalize_service_description(cls, value: str) -> str:
        return value.strip()

    @field_validator("technical_notes")
    @classmethod
    def normalize_technical_notes(cls, value: str | None) -> str | None:
        return value.strip() or None if value is not None else None


class WorkOrderUpdate(BaseModel):
    customer_id: UUID | None = None
    equipment_id: UUID | None = None
    service_description: str | None = Field(default=None, min_length=5)
    technical_notes: str | None = None
    items: list[WorkOrderItemCreate] | None = Field(default=None, min_length=1)

    @field_validator("service_description")
    @classmethod
    def normalize_service_description(cls, value: str | None) -> str | None:
        return value.strip() if value is not None else None

    @field_validator("technical_notes")
    @classmethod
    def normalize_technical_notes(cls, value: str | None) -> str | None:
        return value.strip() or None if value is not None else None


class WorkOrderExecutionUpdate(BaseModel):
    diagnosis: str = Field(min_length=5)
    performed_services: str = Field(min_length=5)
    started_at: datetime
    completed_at: datetime | None = None
    next_maintenance_at: datetime | None = None

    @field_validator("diagnosis", "performed_services")
    @classmethod
    def normalize_execution_text(cls, value: str) -> str:
        return value.strip()


class WorkOrderStatusUpdate(BaseModel):
    status: str = Field(
        pattern="^(scheduled|in_progress|waiting_approval|waiting_parts|completed|cancelled)$"
    )


class WorkOrderItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    service_catalog_id: UUID | None
    description: str
    item_type: str
    quantity: Decimal
    unit_price: Decimal
    created_at: datetime


class WorkOrderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    customer_id: UUID
    equipment_id: UUID | None
    quote_id: UUID | None
    order_number: str
    status: str
    service_description: str
    diagnosis: str | None
    performed_services: str | None
    technical_notes: str | None
    started_at: datetime | None
    completed_at: datetime | None
    next_maintenance_at: datetime | None
    created_at: datetime
    updated_at: datetime
    items: list[WorkOrderItemResponse] = Field(default_factory=list)
    @computed_field
    @property
    def subtotal(self) -> Decimal:
        return sum(
            (
                item.quantity * item.unit_price
                for item in self.items
            ),
            Decimal("0.00"),
        )

    @computed_field
    @property
    def total(self) -> Decimal:
        return self.subtotal


class WorkOrderListResponse(BaseModel):
    items: list[WorkOrderResponse]
    total: int
    page: int
    page_size: int
    pages: int
