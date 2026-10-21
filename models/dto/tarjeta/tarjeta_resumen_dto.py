from models.dto.common_dto import DTOBase


class TarjetaResumenDTO(DTOBase):
    tarjeta_id: int
    tipo_usuario: str
