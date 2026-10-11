from datetime import datetime
from typing import Literal

from pydantic import Field

from .common_dto import DTOBase, RutaSnapshotDTO, VehiculoSnapshotDTO


class TurnoBase(DTOBase):
    conductor_id: int
    fecha_hora_inicio: datetime
    fecha_hora_fin: datetime
    tipo_turno: Literal["MAÑANA", "TARDE", "NOCHE"]
    vehiculo: VehiculoSnapshotDTO
    ruta: RutaSnapshotDTO


class TurnoCreate(TurnoBase):
    id: int = Field(alias="_id")


class TurnoUpdate(DTOBase):
    conductor_id: int | None = None
    fecha_hora_inicio: datetime | None = None
    fecha_hora_fin: datetime | None = None
    tipo_turno: Literal["MAÑANA", "TARDE", "NOCHE"] | None = None
    vehiculo: VehiculoSnapshotDTO | None = None
    ruta: RutaSnapshotDTO | None = None


class TurnoResponse(TurnoBase):
    id: int = Field(alias="_id")
