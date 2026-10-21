from datetime import datetime

from models.dto.common_dto import DTOBase


class TarjetaEntradaDTO(DTOBase):
    usuario_id: int
    tipo_usuario: str
    saldo: float
    fecha_emision: datetime
    fecha_vencimiento: datetime
    estado: str
