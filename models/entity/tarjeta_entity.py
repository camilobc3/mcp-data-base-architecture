from dataclasses import dataclass
from datetime import datetime


@dataclass
class TarjetaEntity:
    _id: int
    usuario_id: int
    usuario: dict[str, object]
    tipo_usuario: str
    saldo: float
    fecha_emision: datetime
    fecha_vencimiento: datetime
    estado: str
