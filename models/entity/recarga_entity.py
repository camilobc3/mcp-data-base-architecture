from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass
class RecargaEntity:
    _id: int
    vendedor_id: int
    estacion_id: int
    tarjeta_id: int
    tarjeta: dict[str, Any]
    vendedor: dict[str, Any]
    fecha_hora: datetime
    monto: float
    forma_pago: str
    estacion: dict[str, Any]
