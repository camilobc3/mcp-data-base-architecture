from business._service_utils import contador_para, obtener_entidad, repositorio_relacionado
from business.contador_service import ContadorService
from data.entity_document import from_document, to_document
from data.tarjeta_repository import TarjetaRepository
from data.usuario_repository import UsuarioRepository
from models.dto.tarjeta.tarjeta_entrada_dto import TarjetaEntradaDTO
from models.dto.tarjeta.tarjeta_salida_dto import TarjetaSalidaDTO
from models.dto.tarjeta.tarjeta_update_dto import TarjetaUpdateDTO
from models.entity.tarjeta_entity import TarjetaEntity
from models.entity.usuario_entity import UsuarioEntity
from models.mappers.tarjeta.tarjeta_mapper import TarjetaMapper


class TarjetaService:
    def __init__(
        self,
        repository: TarjetaRepository | None = None,
        contador_service: ContadorService | None = None,
        *,
        usuario_repository: UsuarioRepository | None = None,
    ) -> None:
        self.repository = repository if repository is not None else TarjetaRepository()
        self.contador_service = (
            contador_service if contador_service is not None else contador_para(self.repository)
        )
        self.usuario_repository = (
            usuario_repository if usuario_repository is not None
            else repositorio_relacionado(self.repository, UsuarioRepository)
        )

    def crear_tarjeta(self, dto: TarjetaEntradaDTO) -> TarjetaSalidaDTO:
        usuario = obtener_entidad(self.usuario_repository, dto.usuario_id, UsuarioEntity)
        entity_id = self.contador_service.obtenerSiguienteId(self.repository.collection.name)
        entity = TarjetaMapper.toEntity(dto, entity_id=entity_id, usuario=usuario)
        saved = self.repository.create(to_document(entity))
        return TarjetaMapper.toResponseDTO(from_document(TarjetaEntity, saved))

    def listar_tarjetas(self, limit: int = 100, offset: int = 0) -> list[TarjetaSalidaDTO]:
        entities = [
            from_document(TarjetaEntity, item)
            for item in self.repository.findAll(limit=limit, offset=offset)
        ]
        return TarjetaMapper.toResponseDTOList(entities)

    def obtener_tarjeta(self, entity_id: int) -> TarjetaSalidaDTO | None:
        item = self.repository.findById(entity_id)
        return (
            TarjetaMapper.toResponseDTO(from_document(TarjetaEntity, item))
            if item is not None else None
        )

    def actualizar_tarjeta(
        self, entity_id: int, dto: TarjetaUpdateDTO
    ) -> TarjetaSalidaDTO | None:
        if self.repository.findById(entity_id) is None:
            return None
        usuario = obtener_entidad(self.usuario_repository, dto.usuario_id, UsuarioEntity)
        entity = TarjetaMapper.toEntity(dto, entity_id=entity_id, usuario=usuario)
        saved = self.repository.update(entity_id, to_document(entity))
        return (
            TarjetaMapper.toResponseDTO(from_document(TarjetaEntity, saved))
            if saved is not None else None
        )

    def eliminar_tarjeta(self, entity_id: int) -> bool:
        return self.repository.delete(entity_id)
