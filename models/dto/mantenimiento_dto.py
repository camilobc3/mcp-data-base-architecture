from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import Field

from .common_dto import DTOBase, RepuestoDTO


class MantenimientoBase(DTOBase):
    vehiculo_id: int
    mecanico_id: int
    fecha: datetime
    tipo_mantenimiento: Literal["PREVENTIVO", "CORRECTIVO"]
    descripcion: str
    costo_total: float | Decimal = Field(ge=0)
    estado: Literal["PROGRAMADO", "EN_PROCESO", "COMPLETADO", "CANCELADO"]
    proximo_mantenimiento: datetime
    repuestos: list[RepuestoDTO]


class MantenimientoCreate(MantenimientoBase):
    id: int = Field(alias="_id")


class MantenimientoUpdate(DTOBase):
    vehiculo_id: int | None = None
    mecanico_id: int | None = None
    fecha: datetime | None = None
    tipo_mantenimiento: Literal["PREVENTIVO", "CORRECTIVO"] | None = None
    descripcion: str | None = None
    costo_total: float | Decimal | None = Field(default=None, ge=0)
    estado: Literal["PROGRAMADO", "EN_PROCESO", "COMPLETADO", "CANCELADO"] | None = None
    proximo_mantenimiento: datetime | None = None
    repuestos: list[RepuestoDTO] | None = None


class MantenimientoResponse(MantenimientoBase):
    id: int = Field(alias="_id")
