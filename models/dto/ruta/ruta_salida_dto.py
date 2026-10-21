from pydantic import Field

from models.dto.common_dto import DTOBase
from models.dto.horarios.horarios_resumen_dto import HorariosResumenDTO
from models.dto.tarifa.tarifa_salida_dto import TarifaSalidaDTO
from models.dto.trayectos.trayectos_resumen_dto import TrayectosResumenDTO


class RutaSalidaDTO(DTOBase):
    id: int = Field(alias="_id")
    nombre: str
    modalidad: str
    descripcion: str
    estado: str
    distancia_km: float
    horarios: list[HorariosResumenDTO]
    trayectos: list[TrayectosResumenDTO]
    tarifas: list[TarifaSalidaDTO]
