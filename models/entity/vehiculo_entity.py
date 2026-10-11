from dataclasses import dataclass
from typing import Any


@dataclass
class VehiculoEntity:
    _id: int
    modelo: str
    marca: str
    a_fabricacion: int
    capacidad_max: int
    estado: str
    tipo_vehiculo: str
    detalles_especificos: dict[str, Any]
