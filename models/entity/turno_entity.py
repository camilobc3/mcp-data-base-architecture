from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass
class TurnoEntity:
    _id: int
    conductor_id: int
    ruta_id: int
    vehiculo_id: str
    fechahorainicio: datetime
    fechahorafin: datetime
    tipo: str
    conductor: dict[str, Any]
    vehiculo: dict[str, Any]
    ruta: dict[str, Any]
