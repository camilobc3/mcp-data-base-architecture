from pydantic import Field

from models.dto.usuario.usuario_entrada_dto import UsuarioEntradaDTO


class UsuarioSalidaDTO(UsuarioEntradaDTO):
    id: int = Field(alias="_id")
