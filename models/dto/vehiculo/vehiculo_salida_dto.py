from pydantic import Field

from models.dto.bus.bus_resumen_dto import BusResumenDTO
from models.dto.cable.cable_resumen_dto import CableResumenDTO
from models.dto.common_dto import DTOBase
from models.dto.metro.metro_resumen_dto import MetroResumenDTO


class VehiculoSalidaDTO(DTOBase):
    id: int = Field(alias="_id")
    placa_o_identificador: str
    modelo: str
    marca: str
    a_fabricacion: int
    capacidad_max: int
    estado: str
    tipo_vehiculo: str
    detalles_especificos: BusResumenDTO | CableResumenDTO | MetroResumenDTO
