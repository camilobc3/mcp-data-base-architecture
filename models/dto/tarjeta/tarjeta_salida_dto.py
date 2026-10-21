from datetime import datetime

from pydantic import Field

from models.dto.common_dto import DTOBase
from models.dto.usuario.usuario_resumen_dto import UsuarioResumenDTO


class TarjetaSalidaDTO(DTOBase):
    id: int = Field(alias="_id")
    usuario: UsuarioResumenDTO
    tipo_usuario: str
    saldo: float
    fecha_emision: datetime
    fecha_vencimiento: datetime
    estado: str
