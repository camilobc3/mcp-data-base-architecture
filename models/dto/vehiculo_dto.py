from typing import Literal

from pydantic import Field

from .common_dto import DTOBase, VehiculoDetallesDTO


class VehiculoBase(DTOBase):
    modelo: str
    marca: str
    a_fabricacion: int
    capacidad_max: int = Field(ge=1)
    estado: Literal["OPERATIVO", "MANTENIMIENTO", "FUERA_DE_SERVICIO"]
    tipo_vehiculo: Literal["BUS", "METRO", "CABLE_AEREO"]
    detalles_especificos: VehiculoDetallesDTO


class VehiculoCreate(VehiculoBase):
    id: int = Field(alias="_id")


class VehiculoUpdate(DTOBase):
    modelo: str | None = None
    marca: str | None = None
    a_fabricacion: int | None = None
    capacidad_max: int | None = Field(default=None, ge=1)
    estado: Literal["OPERATIVO", "MANTENIMIENTO", "FUERA_DE_SERVICIO"] | None = None
    tipo_vehiculo: Literal["BUS", "METRO", "CABLE_AEREO"] | None = None
    detalles_especificos: VehiculoDetallesDTO | None = None


class VehiculoResponse(VehiculoBase):
    id: int = Field(alias="_id")
