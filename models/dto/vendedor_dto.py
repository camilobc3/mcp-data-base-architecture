from pydantic import Field

from .common_dto import DTOBase, DocumentType


class VendedorBase(DTOBase):
    nombre: str
    tipo_documento: DocumentType
    documento: str
    email: str = Field(pattern=r"^.+@.+\..+$")
    telefono: str


class VendedorCreate(VendedorBase):
    vendedor_id: int


class VendedorUpdate(DTOBase):
    nombre: str | None = None
    tipo_documento: DocumentType | None = None
    documento: str | None = None
    email: str | None = Field(default=None, pattern=r"^.+@.+\..+$")
    telefono: str | None = None


class VendedorResponse(VendedorBase):
    vendedor_id: int
