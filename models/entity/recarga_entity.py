from dataclasses import dataclass
from datetime import datetime

from models.entity.resumenes.estacion_resumen import EstacionResumen
from models.entity.resumenes.tarjeta_resumen import TarjetaResumen
from models.entity.resumenes.vendedor_resumen import VendedorResumen


@dataclass
class RecargaEntity:
    _id: int
    tarjeta: TarjetaResumen
    vendedor: VendedorResumen
    fecha_hora: datetime
    monto: float
    forma_pago: str
    estacion: EstacionResumen
