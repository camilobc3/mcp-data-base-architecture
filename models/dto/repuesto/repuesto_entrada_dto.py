from models.dto.common_dto import DTOBase


class RepuestoEntradaDTO(DTOBase):
    repuesto_id: int
    nombre: str
    cantidad: int
    costo_unitario: float
