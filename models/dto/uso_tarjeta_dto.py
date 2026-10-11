from datetime import datetime
from decimal import Decimal

from pydantic import Field

from .common_dto import DTOBase, TorniqueteSnapshotDTO


class UsoTarjetaBase(DTOBase):
    tarjeta_id: int
    fecha_hora: datetime
    monto_descontado: float | Decimal = Field(ge=0)
    saldo_resultante: float | Decimal = Field(ge=0)
    torniquete: TorniqueteSnapshotDTO


class UsoTarjetaCreate(UsoTarjetaBase):
    id: int = Field(alias="_id")


class UsoTarjetaUpdate(DTOBase):
    tarjeta_id: int | None = None
    fecha_hora: datetime | None = None
    monto_descontado: float | Decimal | None = Field(default=None, ge=0)
    saldo_resultante: float | Decimal | None = Field(default=None, ge=0)
    torniquete: TorniqueteSnapshotDTO | None = None


class UsoTarjetaResponse(UsoTarjetaBase):
    id: int = Field(alias="_id")
