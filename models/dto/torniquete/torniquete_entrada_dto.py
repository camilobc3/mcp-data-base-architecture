from models.dto.common_dto import DTOBase


class TorniqueteEntradaDTO(DTOBase):
    torniquete_id: int
    marca: str
    estado: str
