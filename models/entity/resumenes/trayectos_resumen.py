from dataclasses import dataclass


@dataclass
class TrayectosResumen:
    orden: int
    estacion_id: int
    nombre_estacion: str
    distancia_cumulada: float
    es_terminal: bool
