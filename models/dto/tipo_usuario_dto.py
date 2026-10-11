from pydantic import Field

from .common_dto import DTOBase


class TipoUsuarioBase(DTOBase):
    nombre_tipo: str
    descripcion_beneficio: str


class TipoUsuarioCreate(TipoUsuarioBase):
    id: int = Field(alias="_id")


class TipoUsuarioUpdate(DTOBase):
    nombre_tipo: str | None = None
    descripcion_beneficio: str | None = None


class TipoUsuarioResponse(TipoUsuarioBase):
    id: int = Field(alias="_id")
