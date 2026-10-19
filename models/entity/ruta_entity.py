from dataclasses import dataclass

from models.entity.resumenes.horarios_resumen import HorariosResumen
from models.entity.embebidos.tarifa_entity import TarifaEntity
from models.entity.resumenes.trayectos_resumen import TrayectosResumen


@dataclass
class RutaEntity:
    _id: int
    nombre: str
    modalidad: str
    descripcion: str
    estado: str
    distancia_km: float
    horarios: list[HorariosResumen]
    trayectos: list[TrayectosResumen]
    tarifas: list[TarifaEntity]
