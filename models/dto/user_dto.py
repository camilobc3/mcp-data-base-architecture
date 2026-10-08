from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


DocumentType = Literal["CC", "CE", "PASAPORTE"]


class UserBase(BaseModel):
    tipo_documento: DocumentType
    documento: str
    nombre: str
    email: str = Field(pattern=r"^.+@.+\..+$")
    telefono: str
    fecha_registro: datetime


class UserCreate(UserBase):
    id: int = Field(alias="_id")

    model_config = ConfigDict(populate_by_name=True)


class UserUpdate(BaseModel):
    tipo_documento: DocumentType | None = None
    documento: str | None = None
    nombre: str | None = None
    email: str | None = Field(default=None, pattern=r"^.+@.+\..+$")
    telefono: str | None = None
    fecha_registro: datetime | None = None


class User(UserBase):
    id: int = Field(alias="_id")

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)
