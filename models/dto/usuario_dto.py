from datetime import datetime

from pydantic import Field

from .common_dto import DTOBase, DocumentType


class UsuarioBase(DTOBase):
    tipo_documento: DocumentType
    documento: str
    nombre: str
    email: str = Field(pattern=r"^.+@.+\..+$")
    telefono: str
    fecha_registro: datetime


class UsuarioCreate(UsuarioBase):
    id: int = Field(alias="_id")


class UsuarioUpdate(DTOBase):
    tipo_documento: DocumentType | None = None
    documento: str | None = None
    nombre: str | None = None
    email: str | None = Field(default=None, pattern=r"^.+@.+\..+$")
    telefono: str | None = None
    fecha_registro: datetime | None = None


class UsuarioResponse(UsuarioBase):
    id: int = Field(alias="_id")


Usuario = UsuarioResponse
