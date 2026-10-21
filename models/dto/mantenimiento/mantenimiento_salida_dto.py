from datetime import datetime

from pydantic import Field

from models.dto.common_dto import DTOBase
from models.dto.mecanico.mecanico_resumen_dto import MecanicoResumenDTO
from models.dto.repuesto.repuesto_resumen_dto import RepuestoResumenDTO
from models.dto.vehiculo.vehiculo_resumen_dto import VehiculoResumenDTO


class MantenimientoSalidaDTO(DTOBase):
    id: int = Field(alias="_id")
    vehiculo: VehiculoResumenDTO
    mecanico: MecanicoResumenDTO
    fecha: datetime
    tipo_mantenimiento: str
    descripcion: str
    costo_total: float
    estado: str
    proximo_mantenimiento: datetime
    repuestos: list[RepuestoResumenDTO]
