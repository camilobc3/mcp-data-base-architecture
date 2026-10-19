from dataclasses import dataclass
from datetime import datetime

from models.entity.resumenes.usuario_resumen import UsuarioResumen


@dataclass
class TarjetaEntity:
    _id: int
    usuario: UsuarioResumen
    tipo_usuario: str
    saldo: float
    fecha_emision: datetime
    fecha_vencimiento: datetime
    estado: str
