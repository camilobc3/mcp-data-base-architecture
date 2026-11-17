from datetime import datetime

from models.dto.common_dto import DTOBase


class UsoTarjetaEntradaDTO(DTOBase):
    tarjeta_id: int
    fecha_hora: datetime
    monto_descontado: float
    saldo_resultante: float
    torniquete_id: int
    estacion_id: int
