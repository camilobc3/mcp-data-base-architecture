from dataclasses import dataclass


@dataclass
class VendedorEntity:
    _id: int
    nombre: str
    tipo_documento: str
    documento: str
    email: str
    telefono: str
