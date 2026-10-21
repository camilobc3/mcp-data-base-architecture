from models.dto.common_dto import DTOBase


class EstacionResumenDTO(DTOBase):
    estacion_id: int
    nombre: str
