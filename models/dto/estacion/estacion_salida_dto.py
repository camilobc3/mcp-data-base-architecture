from pydantic import Field

from models.dto.common_dto import DTOBase
from models.dto.torniquete.torniquete_salida_dto import TorniqueteSalidaDTO
from models.dto.ubicacion.ubicacion_resumen_dto import UbicacionResumenDTO


class EstacionSalidaDTO(DTOBase):
    id: int = Field(alias="_id")
    nombre: str
    direccion: str
    ubicacion: UbicacionResumenDTO
    tiene_accesibilidad: bool
    estado: str
    torniquetes: list[TorniqueteSalidaDTO]
