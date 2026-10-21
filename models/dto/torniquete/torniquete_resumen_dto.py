from models.dto.common_dto import DTOBase


class TorniqueteResumenDTO(DTOBase):
    torniquete_id: int
    estacion_id: int
    nombre_estacion: str
