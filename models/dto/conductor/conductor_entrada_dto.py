from models.dto.common_dto import DTOBase


class ConductorEntradaDTO(DTOBase):
    nombre: str
    licencia: str
    tipo_documento: str
    documento: str
    email: str
    telefono: str
