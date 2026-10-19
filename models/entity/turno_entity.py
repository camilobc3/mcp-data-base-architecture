from dataclasses import dataclass
from datetime import datetime

from models.entity.resumenes.conductor_resumen import ConductorResumen
from models.entity.resumenes.ruta_resumen import RutaResumen
from models.entity.resumenes.vehiculo_resumen import VehiculoResumen


@dataclass
class TurnoEntity:
    _id: int
    fechahorainicio: datetime
    fechahorafin: datetime
    tipo: str
    conductor: ConductorResumen
    vehiculo: VehiculoResumen
    ruta: RutaResumen
