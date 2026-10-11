from datetime import datetime
from decimal import Decimal

from pydantic import Field

from .common_dto import DTOBase, TarifaSnapshotDTO


class TarifaBase(DTOBase):
    ruta_id: int
    tipo_usuario_id: int
    valor: float | Decimal = Field(ge=0)
    valor_integracion: float | Decimal = Field(ge=0)
    vigencia_desde: datetime
    vigencia_hasta: datetime
    snapshots_descriptivos: TarifaSnapshotDTO


class TarifaCreate(TarifaBase):
    id: int = Field(alias="_id")


class TarifaUpdate(DTOBase):
    ruta_id: int | None = None
    tipo_usuario_id: int | None = None
    valor: float | Decimal | None = Field(default=None, ge=0)
    valor_integracion: float | Decimal | None = Field(default=None, ge=0)
    vigencia_desde: datetime | None = None
    vigencia_hasta: datetime | None = None
    snapshots_descriptivos: TarifaSnapshotDTO | None = None


class TarifaResponse(TarifaBase):
    id: int = Field(alias="_id")
