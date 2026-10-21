from models.dto.common_dto import DTOBase


class MetroEntradaDTO(DTOBase):
    numero_vagones: int
    capacidad_vagon: int
