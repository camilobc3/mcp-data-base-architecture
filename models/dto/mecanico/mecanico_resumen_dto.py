from models.dto.common_dto import DTOBase


class MecanicoResumenDTO(DTOBase):
    mecanico_id: int
    nombre: str
    especialidad: str
