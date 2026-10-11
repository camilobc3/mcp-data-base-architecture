from pydantic import Field

from .common_dto import DTOBase, DocumentType


class MecanicoBase(DTOBase):
    nombre: str
    especialidad: str
    tipo_documento: DocumentType
    documento: str
    email: str = Field(pattern=r"^.+@.+\..+$")
    telefono: str


class MecanicoCreate(MecanicoBase):
    mecanico_id: int


class MecanicoUpdate(DTOBase):
    nombre: str | None = None
    especialidad: str | None = None
    tipo_documento: DocumentType | None = None
    documento: str | None = None
    email: str | None = Field(default=None, pattern=r"^.+@.+\..+$")
    telefono: str | None = None


class MecanicoResponse(MecanicoBase):
    mecanico_id: int
