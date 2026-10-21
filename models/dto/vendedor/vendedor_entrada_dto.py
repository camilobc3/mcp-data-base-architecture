from models.dto.common_dto import DTOBase


class VendedorEntradaDTO(DTOBase):
    nombre: str
    tipo_documento: str
    documento: str
    email: str
    telefono: str
