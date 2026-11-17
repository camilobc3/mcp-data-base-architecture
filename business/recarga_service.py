from business._service_utils import contador_para, obtener_entidad, repositorio_relacionado
from business.contador_service import ContadorService
from data.entity_document import from_document, to_document
from data.estacion_repository import EstacionRepository
from data.recarga_repository import RecargaRepository
from data.tarjeta_repository import TarjetaRepository
from data.vendedor_repository import VendedorRepository
from models.dto.recarga.recarga_entrada_dto import RecargaEntradaDTO
from models.dto.recarga.recarga_salida_dto import RecargaSalidaDTO
from models.dto.recarga.recarga_update_dto import RecargaUpdateDTO
from models.entity.estacion_entity import EstacionEntity
from models.entity.recarga_entity import RecargaEntity
from models.entity.tarjeta_entity import TarjetaEntity
from models.entity.vendedor_entity import VendedorEntity
from models.mappers.recarga.recarga_mapper import RecargaMapper


class RecargaService:
    def __init__(
        self,
        repository: RecargaRepository | None = None,
        contador_service: ContadorService | None = None,
        *,
        tarjeta_repository: TarjetaRepository | None = None,
        vendedor_repository: VendedorRepository | None = None,
        estacion_repository: EstacionRepository | None = None,
    ) -> None:
        self.repository = repository if repository is not None else RecargaRepository()
        self.contador_service = (
            contador_service if contador_service is not None else contador_para(self.repository)
        )
        self.tarjeta_repository = (
            tarjeta_repository if tarjeta_repository is not None
            else repositorio_relacionado(self.repository, TarjetaRepository)
        )
        self.vendedor_repository = (
            vendedor_repository if vendedor_repository is not None
            else repositorio_relacionado(self.repository, VendedorRepository)
        )
        self.estacion_repository = (
            estacion_repository if estacion_repository is not None
            else repositorio_relacionado(self.repository, EstacionRepository)
        )

    def _resolver_relaciones(
        self, dto: RecargaEntradaDTO
    ) -> tuple[TarjetaEntity, VendedorEntity, EstacionEntity]:
        tarjeta = obtener_entidad(self.tarjeta_repository, dto.tarjeta_id, TarjetaEntity)
        vendedor = obtener_entidad(self.vendedor_repository, dto.vendedor_id, VendedorEntity)
        estacion = obtener_entidad(self.estacion_repository, dto.estacion_id, EstacionEntity)
        return tarjeta, vendedor, estacion

    def crear_recarga(self, dto: RecargaEntradaDTO) -> RecargaSalidaDTO:
        tarjeta, vendedor, estacion = self._resolver_relaciones(dto)
        entity_id = self.contador_service.obtenerSiguienteId(self.repository.collection.name)
        entity = RecargaMapper.toEntity(
            dto, entity_id=entity_id, tarjeta=tarjeta, vendedor=vendedor, estacion=estacion
        )
        saved = self.repository.create(to_document(entity))
        return RecargaMapper.toResponseDTO(from_document(RecargaEntity, saved))

    def listar_recargas(self, limit: int = 100, offset: int = 0) -> list[RecargaSalidaDTO]:
        entities = [
            from_document(RecargaEntity, item)
            for item in self.repository.findAll(limit=limit, offset=offset)
        ]
        return RecargaMapper.toResponseDTOList(entities)

    def obtener_recarga(self, entity_id: int) -> RecargaSalidaDTO | None:
        item = self.repository.findById(entity_id)
        return (
            RecargaMapper.toResponseDTO(from_document(RecargaEntity, item))
            if item is not None else None
        )

    def actualizar_recarga(
        self, entity_id: int, dto: RecargaUpdateDTO
    ) -> RecargaSalidaDTO | None:
        if self.repository.findById(entity_id) is None:
            return None
        tarjeta, vendedor, estacion = self._resolver_relaciones(dto)
        entity = RecargaMapper.toEntity(
            dto, entity_id=entity_id, tarjeta=tarjeta, vendedor=vendedor, estacion=estacion
        )
        saved = self.repository.update(entity_id, to_document(entity))
        return (
            RecargaMapper.toResponseDTO(from_document(RecargaEntity, saved))
            if saved is not None else None
        )

    def eliminar_recarga(self, entity_id: int) -> bool:
        return self.repository.delete(entity_id)
