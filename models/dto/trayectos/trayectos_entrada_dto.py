from models.dto.common_dto import DTOBase


class TrayectosEntradaDTO(DTOBase):
    orden: int
    estacion_id: int
    distancia_cumulada: float
    es_terminal: bool
