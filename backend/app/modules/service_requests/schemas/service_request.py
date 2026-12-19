from datetime import datetime
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    field_validator,
)


class ServiceRequestPublicCreate(BaseModel):
    contact_name: str = Field(min_length=2, max_length=180)
    contact_phone: str = Field(min_length=8, max_length=30)
    contact_email: EmailStr | None = None
    service_address: str = Field(min_length=5)
    service_catalog_id: UUID | None = None
    equipment_description: str | None = None
    problem_description: str = Field(min_length=10)
    preferred_date: datetime | None = None

    @field_validator(
        "contact_name",
        "service_address",
        "problem_description",
        "equipment_description",
        mode="before",
    )
    @classmethod
    def strip_text(cls, value):
        if isinstance(value, str):
            value = value.strip()
            return value or None
        return value

    @field_validator("contact_phone")
    @classmethod
    def normalize_phone(cls, value: str) -> str:
        import re

        phone = re.sub(r"\D", "", value)

        if not 10 <= len(phone) <= 13:
            raise ValueError("Informe um telefone válido com DDD.")

        return phone

    @field_validator("contact_email")
    @classmethod
    def normalize_email(cls, value):
        if value:
            return str(value).lower()
        return value


class ServiceRequestStatusUpdate(BaseModel):
    status: str = Field(
        pattern="^(pending|in_review|rejected)$"
    )


class ServiceRequestNotesUpdate(BaseModel):
    internal_notes: str | None = Field(default=None, max_length=5000)

    @field_validator("internal_notes")
    @classmethod
    def strip_notes(cls, value):
        if value is not None:
            return value.strip() or None
        return value


class ServiceRequestCustomerUpdate(BaseModel):
    customer_id: UUID


class ServiceCatalogSummary(BaseModel):
    id: UUID
    name: str
    category: str | None

    model_config = ConfigDict(from_attributes=True)


class RequestAttachmentResponse(BaseModel):
    id: UUID
    file_name: str
    content_type: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ServiceRequestResponse(BaseModel):
    id: UUID
    customer_id: UUID | None
    service_catalog_id: UUID | None
    contact_name: str
    contact_phone: str
    contact_email: EmailStr | None
    service_address: str
    equipment_description: str | None
    problem_description: str
    preferred_date: datetime | None
    status: str
    internal_notes: str | None
    created_at: datetime
    updated_at: datetime
    service: ServiceCatalogSummary | None
    attachments: list[RequestAttachmentResponse] = Field(
        default_factory=list
    )

    model_config = ConfigDict(from_attributes=True)


class ServiceRequestPublicResponse(BaseModel):
    id: UUID
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ServiceRequestListResponse(BaseModel):
    items: list[ServiceRequestResponse]
    total: int
    page: int
    page_size: int
    pages: int
