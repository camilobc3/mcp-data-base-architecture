from models.dto.common_dto import DTOBase


class VendedorResumenDTO(DTOBase):
    vendedor_id: int
    nombre: str
