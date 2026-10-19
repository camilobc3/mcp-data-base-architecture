from dataclasses import dataclass
from datetime import datetime

from models.entity.resumenes.mecanico_resumen import MecanicoResumen
from models.entity.resumenes.repuesto_resumen import RepuestoResumen
from models.entity.resumenes.vehiculo_resumen import VehiculoResumen


@dataclass
class MantenimientoEntity:
    _id: int
    vehiculo: VehiculoResumen
    mecanico: MecanicoResumen
    fecha: datetime
    tipo_mantenimiento: str
    descripcion: str
    costo_total: float
    estado: str
    proximo_mantenimiento: datetime
    repuestos: list[RepuestoResumen]
