from models.dto.common_dto import DTOBase


class MecanicoEntradaDTO(DTOBase):
    nombre: str
    especialidad: str
    tipo_documento: str
    documento: str
    email: str
    telefono: str
