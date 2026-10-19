from dataclasses import dataclass
from datetime import datetime


@dataclass
class TarifaEntity:
    tipo_usuario: str
    valor: float
    valor_integracion: float
    vigencia_desde: datetime
    vigencia_hasta: datetime
