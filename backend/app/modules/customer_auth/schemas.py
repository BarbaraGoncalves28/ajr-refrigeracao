
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, field_validator


class CustomerRegisterRequest(BaseModel):
    name: str = Field(min_length=2, max_length=180)
    phone: str = Field(min_length=8, max_length=30)
    whatsapp: str | None = Field(default=None, max_length=30)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str) -> str:
        value = " ".join(value.split())

        if len(value) < 2:
            raise ValueError("Informe seu nome completo.")

        return value

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: EmailStr) -> str:
        return str(value).strip().lower()

    @field_validator("phone", "whatsapp")
    @classmethod
    def validate_phone(cls, value: str | None) -> str | None:
        if value is None:
            return None

        digits = "".join(
            character for character in value
            if character.isdigit()
        )

        if len(digits) < 8:
            raise ValueError("Informe um telefone válido.")

        return digits


class CustomerLoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: EmailStr) -> str:
        return str(value).strip().lower()


class CustomerRegistrationResponse(BaseModel):
    message: str


class CustomerAccountResponse(BaseModel):
    id: UUID
    name: str
    email: EmailStr
    phone: str
