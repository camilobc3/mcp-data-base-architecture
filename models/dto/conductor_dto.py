from pydantic import Field

from .common_dto import DTOBase, DocumentType


class ConductorBase(DTOBase):
    nombre: str
    licencia: str
    tipo_documento: DocumentType
    documento: str
    email: str = Field(pattern=r"^.+@.+\..+$")
    telefono: str


class ConductorCreate(ConductorBase):
    id: int = Field(alias="_id")


class ConductorUpdate(DTOBase):
    nombre: str | None = None
    licencia: str | None = None
    tipo_documento: DocumentType | None = None
    documento: str | None = None
    email: str | None = Field(default=None, pattern=r"^.+@.+\..+$")
    telefono: str | None = None


class ConductorResponse(ConductorBase):
    id: int = Field(alias="_id")
