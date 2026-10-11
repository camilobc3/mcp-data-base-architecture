from dataclasses import dataclass


@dataclass
class ConductorEntity:
    _id: int
    nombre: str
    licencia: str
    tipo_documento: str
    documento: str
    email: str
    telefono: str
