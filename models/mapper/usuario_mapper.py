from collections.abc import Mapping
from typing import Any

from models.dto.usuario_dto import Usuario, UsuarioCreate
from models.entity.usuario_entity import UsuarioEntity


class UsuarioMapper:
    """Mapea usuarios entre DTOs, entidades y documentos de MongoDB."""

    @staticmethod
    def to_entity(usuario_dto: UsuarioCreate) -> UsuarioEntity:
        data = usuario_dto.model_dump(by_alias=True)
        return UsuarioEntity(**data)

    @staticmethod
    def to_response_dto(usuario: UsuarioEntity | Mapping[str, Any]) -> Usuario:
        data = dict(usuario) if isinstance(usuario, Mapping) else {
            "_id": usuario._id,
            "tipo_documento": usuario.tipo_documento,
            "documento": usuario.documento,
            "nombre": usuario.nombre,
            "email": usuario.email,
            "telefono": usuario.telefono,
            "fecha_registro": usuario.fecha_registro,
        }
        return Usuario.model_validate(data)

    to_dto = to_response_dto
