from models.dto.common_dto import DTOBase
from models.dto.torniquete.torniquete_entrada_dto import TorniqueteEntradaDTO
from models.dto.ubicacion.ubicacion_entrada_dto import UbicacionEntradaDTO


class EstacionEntradaDTO(DTOBase):
    nombre: str
    direccion: str
    ubicacion: UbicacionEntradaDTO
    tiene_accesibilidad: bool
    estado: str
    torniquetes: list[TorniqueteEntradaDTO]
