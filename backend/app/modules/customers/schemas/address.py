from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class CustomerAddressCreate(BaseModel):
    label: str = Field(default="Principal", min_length=1, max_length=60)
    zip_code: str | None = Field(default=None, max_length=10)
    street: str = Field(min_length=1, max_length=180)
    number: str = Field(min_length=1, max_length=20)
    complement: str | None = Field(default=None, max_length=120)
    neighborhood: str = Field(min_length=1, max_length=120)
    city: str = Field(min_length=1, max_length=120)
    state: str = Field(min_length=2, max_length=2)
    is_primary: bool = False


class CustomerAddressUpdate(BaseModel):
    label: str | None = Field(default=None, min_length=1, max_length=60)
    zip_code: str | None = Field(default=None, max_length=10)
    street: str | None = Field(default=None, min_length=1, max_length=180)
    number: str | None = Field(default=None, min_length=1, max_length=20)
    complement: str | None = Field(default=None, max_length=120)
    neighborhood: str | None = Field(default=None, min_length=1, max_length=120)
    city: str | None = Field(default=None, min_length=1, max_length=120)
    state: str | None = Field(default=None, min_length=2, max_length=2)
    is_primary: bool | None = None


class CustomerAddressResponse(BaseModel):
    id: UUID
    customer_id: UUID
    label: str
    zip_code: str | None
    street: str
    number: str
    complement: str | None
    neighborhood: str
    city: str
    state: str
    is_primary: bool

    model_config = ConfigDict(from_attributes=True)
