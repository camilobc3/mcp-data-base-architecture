from models.dto.common_dto import DTOBase


class ConductorResumenDTO(DTOBase):
    conductor_id: int
    nombre: str
    licencia: str
