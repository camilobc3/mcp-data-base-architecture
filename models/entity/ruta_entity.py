from dataclasses import dataclass
from typing import Any


@dataclass
class RutaEntity:
    _id: int
    estacion_id: int
    nombre: str
    modalidad: str
    descripcion: str
    estado: str
    distancia_km: float
    horarios: list[dict[str, Any]]
    trayectos: list[dict[str, Any]]
    tarifas: list[dict[str, Any]]
