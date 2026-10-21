from models.dto.common_dto import DTOBase


class UsuarioResumenDTO(DTOBase):
    usuario_id: int
    nombre: str
