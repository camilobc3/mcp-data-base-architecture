from dataclasses import dataclass

from models.entity.embebidos.torniquete_entity import TorniqueteEntity
from models.entity.resumenes.ubicacion_resumen import UbicacionResumen


@dataclass
class EstacionEntity:
    _id: int
    nombre: str
    direccion: str
    ubicacion: UbicacionResumen
    tiene_accesibilidad: bool
    estado: str
    torniquetes: list[TorniqueteEntity]
