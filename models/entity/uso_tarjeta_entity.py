from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass
class UsoTarjetaEntity:
    _id: int
    tarjeta_id: int
    tarjeta: dict[str, Any]
    fecha_hora: datetime
    monto_descontado: float
    saldo_resultante: float
    torniquete: dict[str, Any]
