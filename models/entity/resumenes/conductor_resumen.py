from dataclasses import dataclass


@dataclass
class ConductorResumen:
    conductor_id: int
    nombre: str
    licencia: str
