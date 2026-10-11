from typing import Any

from data.usuario_repository import UsuarioRepository
from models.dto.usuario_dto import Usuario, UsuarioCreate, UsuarioUpdate
from models.mapper.usuario_mapper import UsuarioMapper


class UsuarioService:
    """Servicio de negocio para usuarios almacenados en MongoDB."""

    def __init__(self, repository: UsuarioRepository | None = None) -> None:
        self.repository = repository or UsuarioRepository()

    def crear_usuario(self, usuario_dto: UsuarioCreate) -> Usuario:
        existing = self.repository.findById(usuario_dto.id)
        if existing is not None:
            raise ValueError(f"El usuario con id {usuario_dto.id} ya existe")

        usuario = UsuarioMapper.to_entity(usuario_dto)
        saved = self.repository.save({
            "_id": usuario._id,
            "tipo_documento": usuario.tipo_documento,
            "documento": usuario.documento,
            "nombre": usuario.nombre,
            "email": usuario.email,
            "telefono": usuario.telefono,
            "fecha_registro": usuario.fecha_registro,
        })
        return UsuarioMapper.to_dto(saved)

    def listar_usuarios(self) -> list[Usuario]:
        return [
            UsuarioMapper.to_dto(usuario)
            for usuario in self.repository.findAll()
        ]

    def obtener_usuario(self, usuario_id: int) -> Usuario | None:
        usuario = self.repository.findById(usuario_id)
        return UsuarioMapper.to_dto(usuario) if usuario is not None else None

    def actualizar_usuario(self, usuario_id: int, update: UsuarioUpdate) -> Usuario | None:
        current = self.repository.findById(usuario_id)
        if current is None:
            return None

        changes = update.model_dump(exclude_unset=True, exclude_none=True)
        updated: dict[str, Any] = {**current, **changes, "_id": usuario_id}
        validated = Usuario.model_validate(updated)
        saved = self.repository.save(validated.model_dump(by_alias=True))
        return UsuarioMapper.to_dto(saved)

    def eliminar_usuario(self, usuario_id: int) -> bool:
        return self.repository.delete(usuario_id)

    def consultar_usuarios(self, query: str) -> list[Usuario]:
        return [
            UsuarioMapper.to_dto(usuario)
            for usuario in self.repository.query(query)
        ]
