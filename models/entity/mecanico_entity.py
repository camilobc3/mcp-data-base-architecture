from dataclasses import dataclass


@dataclass
class MecanicoEntity:
    _id: int
    nombre: str
    especialidad: str
    tipo_documento: str
    documento: str
    email: str
    telefono: str
