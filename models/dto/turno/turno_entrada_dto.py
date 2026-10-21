from datetime import datetime

from models.dto.common_dto import DTOBase


class TurnoEntradaDTO(DTOBase):
    fechahorainicio: datetime
    fechahorafin: datetime
    tipo: str
    conductor_id: int
    vehiculo_id: int
    ruta_id: int
