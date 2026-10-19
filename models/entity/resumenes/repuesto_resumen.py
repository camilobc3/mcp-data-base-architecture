from dataclasses import dataclass


@dataclass
class RepuestoResumen:
    repuesto_id: int
    nombre: str
    cantidad: int
    costo_unitario: float
