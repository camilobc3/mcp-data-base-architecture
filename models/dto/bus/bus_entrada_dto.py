from models.dto.common_dto import DTOBase


class BusEntradaDTO(DTOBase):
    placa: str
    combustible: str
