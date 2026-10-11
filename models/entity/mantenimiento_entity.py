from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass
class MantenimientoEntity:
    _id: int
    mecanico_id: int
    vehiculo_id: int
    vehiculo: dict[str, Any]
    mecanico: dict[str, Any]
    fecha: datetime
    tipo_mantenimiento: str
    descripcion: str
    costo_total: float
    estado: str
    proximo_mantenimiento: datetime
    repuestos: list[dict[str, Any]]
