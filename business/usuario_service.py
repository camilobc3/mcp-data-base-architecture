from business._service_utils import contador_para
from business.contador_service import ContadorService
from data.entity_document import from_document, to_document
from data.usuario_repository import UsuarioRepository
from models.dto.usuario.usuario_entrada_dto import UsuarioEntradaDTO
from models.dto.usuario.usuario_salida_dto import UsuarioSalidaDTO
from models.dto.usuario.usuario_update_dto import UsuarioUpdateDTO
from models.entity.usuario_entity import UsuarioEntity
from models.mappers.usuario.usuario_mapper import UsuarioMapper


class UsuarioService:
    def __init__(
        self,
        repository: UsuarioRepository | None = None,
        contador_service: ContadorService | None = None,
    ) -> None:
        self.repository = repository if repository is not None else UsuarioRepository()
        self.contador_service = (
            contador_service if contador_service is not None else contador_para(self.repository)
        )

    def crear_usuario(self, usuario_dto: UsuarioEntradaDTO) -> UsuarioSalidaDTO:
        entity_id = self.contador_service.obtenerSiguienteId(self.repository.collection.name)
        usuario = UsuarioMapper.toEntity(usuario_dto, entity_id=entity_id)
        saved = self.repository.create(to_document(usuario))
        return UsuarioMapper.toResponseDTO(from_document(UsuarioEntity, saved))

    def listar_usuarios(self, limit: int = 100, offset: int = 0) -> list[UsuarioSalidaDTO]:
        return UsuarioMapper.toResponseDTOList([
            from_document(UsuarioEntity, item)
            for item in self.repository.findAll(limit=limit, offset=offset)
        ])

    def obtener_usuario(self, usuario_id: int) -> UsuarioSalidaDTO | None:
        item = self.repository.findById(usuario_id)
        return (
            UsuarioMapper.toResponseDTO(from_document(UsuarioEntity, item))
            if item is not None else None
        )

    def actualizar_usuario(
        self, usuario_id: int, update: UsuarioUpdateDTO
    ) -> UsuarioSalidaDTO | None:
        if self.repository.findById(usuario_id) is None:
            return None
        usuario = UsuarioMapper.toEntity(update, entity_id=usuario_id)
        saved = self.repository.update(usuario_id, to_document(usuario))
        return (
            UsuarioMapper.toResponseDTO(from_document(UsuarioEntity, saved))
            if saved is not None else None
        )

    def eliminar_usuario(self, usuario_id: int) -> bool:
        return self.repository.delete(usuario_id)

    def consultar_usuarios(
        self, query: str, limit: int = 100, offset: int = 0
    ) -> list[UsuarioSalidaDTO]:
        return UsuarioMapper.toResponseDTOList([
            from_document(UsuarioEntity, item)
            for item in self.repository.query(query, limit=limit, offset=offset)
        ])
