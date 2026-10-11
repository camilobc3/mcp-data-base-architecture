from dataclasses import dataclass
from typing import Any


@dataclass
class EstacionEntity:
    _id: str
    nombre: str
    direccion: str
    ubicacion:str
    tiene_accesibilidad: bool
    estado: str
    torniquetes: list[dict[str, Any]]
