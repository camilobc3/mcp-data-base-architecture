from datetime import datetime

from models.dto.common_dto import DTOBase


class TarifaEntradaDTO(DTOBase):
    tipo_usuario: str
    valor: float
    valor_integracion: float
    vigencia_desde: datetime
    vigencia_hasta: datetime
