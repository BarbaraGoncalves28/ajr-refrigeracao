from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.modules.customers.schemas.address import (
    CustomerAddressCreate,
    CustomerAddressResponse,
)


class CustomerCreate(BaseModel):
    name: str = Field(min_length=2, max_length=180)
    phone: str = Field(min_length=8, max_length=30)
    whatsapp: str | None = Field(default=None, max_length=30)
    email: EmailStr | None = None
    document: str | None = Field(default=None, max_length=20)
    notes: str | None = None
    addresses: list[CustomerAddressCreate] = Field(default_factory=list)


class CustomerUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=180)
    phone: str | None = Field(default=None, min_length=8, max_length=30)
    whatsapp: str | None = Field(default=None, max_length=30)
    email: EmailStr | None = None
    document: str | None = Field(default=None, max_length=20)
    notes: str | None = None


class CustomerResponse(BaseModel):
    id: UUID
    name: str
    phone: str
    whatsapp: str | None
    email: EmailStr | None
    document: str | None
    notes: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime
    addresses: list[CustomerAddressResponse] = []

    model_config = ConfigDict(from_attributes=True)


class CustomerListResponse(BaseModel):
    items: list[CustomerResponse]
    total: int
    page: int
    page_size: int
    pages: int
