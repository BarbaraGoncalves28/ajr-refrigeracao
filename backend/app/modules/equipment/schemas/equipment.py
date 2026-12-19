from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class EquipmentCreate(BaseModel):
    customer_id: UUID
    equipment_type_id: UUID
    address_id: UUID | None = None

    brand: str | None = Field(default=None, max_length=100)
    model: str | None = Field(default=None, max_length=120)
    serial_number: str | None = Field(default=None, max_length=120)
    capacity_btu: int | None = Field(default=None, gt=0)
    refrigerant: str | None = Field(default=None, max_length=40)
    installation_date: date | None = None
    location_description: str | None = Field(default=None, max_length=180)
    notes: str | None = None


class EquipmentUpdate(BaseModel):
    customer_id: UUID | None = None
    equipment_type_id: UUID | None = None
    address_id: UUID | None = None

    brand: str | None = Field(default=None, max_length=100)
    model: str | None = Field(default=None, max_length=120)
    serial_number: str | None = Field(default=None, max_length=120)
    capacity_btu: int | None = Field(default=None, gt=0)
    refrigerant: str | None = Field(default=None, max_length=40)
    installation_date: date | None = None
    location_description: str | None = Field(default=None, max_length=180)
    notes: str | None = None


class EquipmentCustomerSummary(BaseModel):
    id: UUID
    name: str
    phone: str

    model_config = ConfigDict(from_attributes=True)


class EquipmentTypeSummary(BaseModel):
    id: UUID
    name: str
    description: str | None

    model_config = ConfigDict(from_attributes=True)


class EquipmentAddressSummary(BaseModel):
    id: UUID
    label: str
    street: str
    number: str
    neighborhood: str
    city: str
    state: str

    model_config = ConfigDict(from_attributes=True)


class EquipmentResponse(BaseModel):
    id: UUID
    customer_id: UUID
    equipment_type_id: UUID
    address_id: UUID | None

    brand: str | None
    model: str | None
    serial_number: str | None
    capacity_btu: int | None
    refrigerant: str | None
    installation_date: date | None
    location_description: str | None
    notes: str | None
    is_active: bool

    created_at: datetime
    updated_at: datetime

    customer: EquipmentCustomerSummary
    equipment_type: EquipmentTypeSummary
    address: EquipmentAddressSummary | None

    model_config = ConfigDict(from_attributes=True)


class EquipmentListResponse(BaseModel):
    items: list[EquipmentResponse]
    total: int
    page: int
    page_size: int
    pages: int