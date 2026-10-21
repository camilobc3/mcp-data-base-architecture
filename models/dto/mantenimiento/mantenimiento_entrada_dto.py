from datetime import datetime

from models.dto.common_dto import DTOBase
from models.dto.repuesto.repuesto_entrada_dto import RepuestoEntradaDTO


class MantenimientoEntradaDTO(DTOBase):
    vehiculo_id: int
    mecanico_id: int
    fecha: datetime
    tipo_mantenimiento: str
    descripcion: str
    costo_total: float
    estado: str
    proximo_mantenimiento: datetime
    repuestos: list[RepuestoEntradaDTO]
