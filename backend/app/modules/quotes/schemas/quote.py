
from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, computed_field, field_validator


class QuoteItemCreate(BaseModel):
    service_catalog_id: UUID | None = None
    description: str = Field(min_length=2, max_length=255)
    details: str | None = None
    quantity: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    unit_price: Decimal = Field(ge=0, max_digits=12, decimal_places=2)

    @field_validator("description", "details")
    @classmethod
    def strip_text(cls, value):
        if isinstance(value, str):
            return value.strip() or None
        return value


class QuoteCreate(BaseModel):
    customer_id: UUID
    service_request_id: UUID | None = None
    valid_until: datetime | None = None
    notes: str | None = None
    terms: str | None = None
    items: list[QuoteItemCreate] = Field(min_length=1)

    @field_validator("notes", "terms")
    @classmethod
    def strip_optional_text(cls, value):
        if isinstance(value, str):
            return value.strip() or None
        return value


class QuoteUpdate(BaseModel):
    customer_id: UUID | None = None
    service_request_id: UUID | None = None
    valid_until: datetime | None = None
    notes: str | None = None
    terms: str | None = None
    items: list[QuoteItemCreate] | None = Field(default=None, min_length=1)

    @field_validator("notes", "terms")
    @classmethod
    def strip_optional_text(cls, value):
        if isinstance(value, str):
            return value.strip() or None
        return value


class QuoteStatusUpdate(BaseModel):
    status: str = Field(pattern="^(sent|approved|rejected|expired)$")


class QuoteItemResponse(BaseModel):
    id: UUID
    service_catalog_id: UUID | None
    description: str
    details: str | None
    quantity: Decimal
    unit_price: Decimal
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class QuoteResponse(BaseModel):
    id: UUID
    customer_id: UUID
    service_request_id: UUID | None
    quote_number: str
    status: str
    issued_at: datetime | None
    valid_until: datetime | None
    notes: str | None
    terms: str | None
    created_at: datetime
    updated_at: datetime
    items: list[QuoteItemResponse]

    @computed_field
    @property
    def subtotal(self) -> Decimal:
        return sum(
            (
                item.quantity * item.unit_price
                for item in self.items
            ),
            start=Decimal("0.00"),
        )

    @computed_field
    @property
    def total(self) -> Decimal:
        return self.subtotal

    model_config = ConfigDict(from_attributes=True)


class QuoteListResponse(BaseModel):
    items: list[QuoteResponse]
    total: int
    page: int
    page_size: int
    pages: int
