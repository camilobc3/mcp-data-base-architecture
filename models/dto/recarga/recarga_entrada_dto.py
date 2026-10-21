from datetime import datetime

from models.dto.common_dto import DTOBase


class RecargaEntradaDTO(DTOBase):
    tarjeta_id: int
    vendedor_id: int
    fecha_hora: datetime
    monto: float
    forma_pago: str
    estacion_id: int
