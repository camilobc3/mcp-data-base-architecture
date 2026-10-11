from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import Field

from .common_dto import DTOBase


class TarjetaBase(DTOBase):
    usuario_id: int
    saldo: float | Decimal = Field(ge=0)
    fecha_emision: datetime
    fecha_vencimiento: datetime
    estado: Literal["ACTIVA", "INACTIVA", "BLOQUEADA", "VENCIDA"]


class TarjetaCreate(TarjetaBase):
    id: int = Field(alias="_id")


class TarjetaUpdate(DTOBase):
    usuario_id: int | None = None
    saldo: float | Decimal | None = Field(default=None, ge=0)
    fecha_emision: datetime | None = None
    fecha_vencimiento: datetime | None = None
    estado: Literal["ACTIVA", "INACTIVA", "BLOQUEADA", "VENCIDA"] | None = None


class TarjetaResponse(TarjetaBase):
    id: int = Field(alias="_id")
