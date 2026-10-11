from typing import Literal

from pydantic import Field

from .common_dto import DTOBase, TorniqueteDTO, UbicacionDTO


class EstacionBase(DTOBase):
    nombre: str
    direccion: str
    ubicacion: UbicacionDTO
    tiene_accesibilidad: bool
    estado: Literal["ACTIVA", "INACTIVA"]
    torniquetes: list[TorniqueteDTO]


class EstacionCreate(EstacionBase):
    id: int = Field(alias="_id")


class EstacionUpdate(DTOBase):
    nombre: str | None = None
    direccion: str | None = None
    ubicacion: UbicacionDTO | None = None
    tiene_accesibilidad: bool | None = None
    estado: Literal["ACTIVA", "INACTIVA"] | None = None
    torniquetes: list[TorniqueteDTO] | None = None


class EstacionResponse(EstacionBase):
    id: int = Field(alias="_id")
