from models.dto.common_dto import DTOBase


class ConsultaCasoPruebaEntradaDTO(DTOBase):
    codigo: str
    ground_truth: str
