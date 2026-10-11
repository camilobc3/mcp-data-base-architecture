from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


DocumentType = Literal["CC", "CE", "PASAPORTE"]


class DTOBase(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class UbicacionDTO(DTOBase):
    latitud: float = Field(ge=-90, le=90)
    longitud: float = Field(ge=-180, le=180)


class TorniqueteDTO(DTOBase):
    torniquete_id: int
    marca: str
    estado: Literal["OPERATIVO", "DANADO", "MANTENIMIENTO"]


class RepuestoDTO(DTOBase):
    repuesto_id: int
    nombre: str
    cantidad: int = Field(ge=1)
    costo_unitario: float | Decimal = Field(ge=0)


class HorarioDTO(DTOBase):
    horario_id: int
    tipo_dia: Literal["HABIL", "SABADO", "FESTIVO"]
    primer_servicio: str = Field(pattern=r"^([01]\d|2[0-3]):[0-5]\d$")
    ultimo_servicio: str = Field(pattern=r"^([01]\d|2[0-3]):[0-5]\d$")
    hora_pico_inicio: str = Field(pattern=r"^([01]\d|2[0-3]):[0-5]\d$")
    hora_pico_fin: str = Field(pattern=r"^([01]\d|2[0-3]):[0-5]\d$")


class TrayectoDTO(DTOBase):
    orden: int
    estacion_id: int
    nombre_estacion: str
    distancia_cumulada: float | Decimal | int = Field(ge=0)
    es_terminal: bool


class TarifaSnapshotDTO(DTOBase):
    nombre_ruta: str
    nombre_tipo_usuario: str


class VehiculoDetallesDTO(DTOBase):
    placa: str | None = None
    combustible: str | None = None
    peso_max_kg: float | Decimal | int | None = None


class EstacionSnapshotDTO(DTOBase):
    estacion_id: int
    nombre: str


class TorniqueteSnapshotDTO(DTOBase):
    torniquete_id: int
    estacion_id: int
    nombre_estacion: str


class VehiculoSnapshotDTO(DTOBase):
    vehiculo_id: int
    placa_o_identificador: str
    tipo_vehiculo: str


class RutaSnapshotDTO(DTOBase):
    ruta_id: int
    nombre_ruta: str
