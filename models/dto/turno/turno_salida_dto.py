from datetime import datetime

from pydantic import Field

from models.dto.common_dto import DTOBase
from models.dto.conductor.conductor_resumen_dto import ConductorResumenDTO
from models.dto.ruta.ruta_resumen_dto import RutaResumenDTO
from models.dto.vehiculo.vehiculo_resumen_dto import VehiculoResumenDTO


class TurnoSalidaDTO(DTOBase):
    id: int = Field(alias="_id")
    fechahorainicio: datetime
    fechahorafin: datetime
    tipo: str
    conductor: ConductorResumenDTO
    vehiculo: VehiculoResumenDTO
    ruta: RutaResumenDTO
