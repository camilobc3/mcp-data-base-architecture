from models.dto.common_dto import DTOBase
from models.dto.horarios.horarios_entrada_dto import HorariosEntradaDTO
from models.dto.tarifa.tarifa_entrada_dto import TarifaEntradaDTO
from models.dto.trayectos.trayectos_entrada_dto import TrayectosEntradaDTO


class RutaEntradaDTO(DTOBase):
    nombre: str
    modalidad: str
    descripcion: str
    estado: str
    distancia_km: float
    horarios: list[HorariosEntradaDTO]
    trayectos: list[TrayectosEntradaDTO]
    tarifas: list[TarifaEntradaDTO]
