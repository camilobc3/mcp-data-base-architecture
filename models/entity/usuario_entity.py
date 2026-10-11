from dataclasses import dataclass
from datetime import datetime


@dataclass
class UsuarioEntity:
    _id: int
    tipo_documento: str
    documento: str
    nombre: str
    email: str
    telefono: str
    fecha_registro: datetime
