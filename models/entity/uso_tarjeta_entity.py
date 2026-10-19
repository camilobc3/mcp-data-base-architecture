from dataclasses import dataclass
from datetime import datetime

from models.entity.resumenes.tarjeta_resumen import TarjetaResumen
from models.entity.resumenes.torniquete_resumen import TorniqueteResumen


@dataclass
class UsoTarjetaEntity:
    _id: int
    tarjeta: TarjetaResumen
    fecha_hora: datetime
    monto_descontado: float
    saldo_resultante: float
    torniquete: TorniqueteResumen
