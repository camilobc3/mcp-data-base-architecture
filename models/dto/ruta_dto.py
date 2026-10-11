from decimal import Decimal
from typing import Literal

from pydantic import Field

from .common_dto import DTOBase, HorarioDTO, TrayectoDTO


class RutaBase(DTOBase):
    nombre: str
    modalidad: str
    descripcion: str
    estado: Literal["ACTIVA", "INACTIVA"]
    distancia_km: float | Decimal = Field(ge=0)
    horarios: list[HorarioDTO]
    trayectos: list[TrayectoDTO]


class RutaCreate(RutaBase):
    id: int = Field(alias="_id")


class RutaUpdate(DTOBase):
    nombre: str | None = None
    modalidad: str | None = None
    descripcion: str | None = None
    estado: Literal["ACTIVA", "INACTIVA"] | None = None
    distancia_km: float | Decimal | None = Field(default=None, ge=0)
    horarios: list[HorarioDTO] | None = None
    trayectos: list[TrayectoDTO] | None = None


class RutaResponse(RutaBase):
    id: int = Field(alias="_id")
