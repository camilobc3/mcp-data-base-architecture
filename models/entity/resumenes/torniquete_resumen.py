from dataclasses import dataclass


@dataclass
class TorniqueteResumen:
    torniquete_id: int
    estacion_id: int
    nombre_estacion: str
