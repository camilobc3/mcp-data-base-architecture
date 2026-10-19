from dataclasses import dataclass


@dataclass
class MecanicoResumen:
    mecanico_id: int
    nombre: str
    especialidad: str
