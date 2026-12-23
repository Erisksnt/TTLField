from datetime import datetime
from typing import Literal
import re

from pydantic import BaseModel, EmailStr, Field, field_validator


class InviteCreate(BaseModel):
    email: EmailStr
    role: Literal["admin", "viewer"] = "viewer"

    @field_validator("email")
    @classmethod
    def validate_company_domain(cls, value: EmailStr) -> EmailStr:
        if not str(value).lower().endswith("@totallinks.com.br"):
            raise ValueError("O convite deve ser enviado para um e-mail @totallinks.com.br")
        return value


class InviteResponse(BaseModel):
    id: str
    email: EmailStr
    role: Literal["admin", "viewer"]
    expires_at: datetime
    token: str


class InviteAccept(BaseModel):
    token: str = Field(..., min_length=32)
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=8, max_length=100)
    full_name: str | None = Field(default=None, max_length=100)

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        if not re.search(r"[A-Z]", value):
            raise ValueError("A senha deve conter pelo menos uma letra maiúscula")
        if not re.search(r"[a-z]", value):
            raise ValueError("A senha deve conter pelo menos uma letra minúscula")
        if not re.search(r"[0-9]", value):
            raise ValueError("A senha deve conter pelo menos um número")
        return value
