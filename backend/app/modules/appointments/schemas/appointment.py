
from datetime import datetime
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)


class AppointmentCreate(BaseModel):
    work_order_id: UUID
    customer_id: UUID
    starts_at: datetime
    ends_at: datetime
    service_address: str = Field(min_length=5)
    notes: str | None = None

    @field_validator("starts_at", "ends_at")
    @classmethod
    def validate_timezone(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("A data deve conter informação de fuso horário.")
        return value

    @field_validator("service_address")
    @classmethod
    def normalize_address(cls, value: str) -> str:
        return value.strip()

    @field_validator("notes")
    @classmethod
    def normalize_notes(cls, value: str | None) -> str | None:
        return value.strip() or None if value is not None else None

    @model_validator(mode="after")
    def validate_period(self):
        if self.ends_at <= self.starts_at:
            raise ValueError("O horário de término deve ser posterior ao início.")
        return self


class AppointmentUpdate(BaseModel):
    service_address: str | None = Field(default=None, min_length=5)
    notes: str | None = None

    @field_validator("service_address")
    @classmethod
    def normalize_address(cls, value: str | None) -> str | None:
        return value.strip() if value is not None else None

    @field_validator("notes")
    @classmethod
    def normalize_notes(cls, value: str | None) -> str | None:
        return value.strip() or None if value is not None else None


class AppointmentReschedule(BaseModel):
    starts_at: datetime
    ends_at: datetime
    service_address: str | None = Field(default=None, min_length=5)
    notes: str | None = None

    @field_validator("starts_at", "ends_at")
    @classmethod
    def validate_timezone(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("A data deve conter informação de fuso horário.")
        return value

    @field_validator("service_address")
    @classmethod
    def normalize_address(cls, value: str | None) -> str | None:
        return value.strip() if value is not None else None

    @field_validator("notes")
    @classmethod
    def normalize_notes(cls, value: str | None) -> str | None:
        return value.strip() or None if value is not None else None

    @model_validator(mode="after")
    def validate_period(self):
        if self.ends_at <= self.starts_at:
            raise ValueError("O horário de término deve ser posterior ao início.")
        return self


class AppointmentStatusUpdate(BaseModel):
    status: str = Field(pattern="^(completed|cancelled)$")


class AppointmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    work_order_id: UUID
    customer_id: UUID
    starts_at: datetime
    ends_at: datetime
    status: str
    service_address: str
    notes: str | None
    created_at: datetime
    updated_at: datetime


class AppointmentListResponse(BaseModel):
    items: list[AppointmentResponse]
    total: int
    page: int
    page_size: int
    pages: int
