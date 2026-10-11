from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import Field

from .common_dto import DTOBase, EstacionSnapshotDTO


class RecargaBase(DTOBase):
    tarjeta_id: int
    vendedor_id: int
    codigo_tarjeta: int
    fecha_hora: datetime
    monto: float | Decimal = Field(ge=0)
    forma_pago: Literal["EFECTIVO", "TARJETA", "TRANSFERENCIA"]
    estacion: EstacionSnapshotDTO


class RecargaCreate(RecargaBase):
    id: int = Field(alias="_id")


class RecargaUpdate(DTOBase):
    tarjeta_id: int | None = None
    vendedor_id: int | None = None
    codigo_tarjeta: int | None = None
    fecha_hora: datetime | None = None
    monto: float | Decimal | None = Field(default=None, ge=0)
    forma_pago: Literal["EFECTIVO", "TARJETA", "TRANSFERENCIA"] | None = None
    estacion: EstacionSnapshotDTO | None = None


class RecargaResponse(RecargaBase):
    id: int = Field(alias="_id")
