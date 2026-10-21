from models.dto.common_dto import DTOBase


class CableEntradaDTO(DTOBase):
    numero_cabina: int
    peso_max_kg: float
