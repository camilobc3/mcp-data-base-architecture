from dataclasses import dataclass

from models.entity.resumenes.bus_resumen import BusResumen
from models.entity.resumenes.cable_resumen import CableResumen
from models.entity.resumenes.metro_resumen import MetroResumen


@dataclass
class VehiculoEntity:
    _id: int
    placa_o_identificador: str
    modelo: str
    marca: str
    a_fabricacion: int
    capacidad_max: int
    estado: str
    tipo_vehiculo: str
    detalles_especificos: BusResumen | CableResumen | MetroResumen
