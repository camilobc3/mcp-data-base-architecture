from datetime import datetime

from models.dto.common_dto import DTOBase


class UsuarioEntradaDTO(DTOBase):
    tipo_documento: str
    documento: str
    nombre: str
    email: str
    telefono: str
    fecha_registro: datetime
