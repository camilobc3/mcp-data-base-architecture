from business._service_utils import contador_para, obtener_entidad, repositorio_relacionado
from business.contador_service import ContadorService
from data.entity_document import from_document, to_document
from data.estacion_repository import EstacionRepository
from data.ruta_repository import RutaRepository
from models.dto.ruta.ruta_entrada_dto import RutaEntradaDTO
from models.dto.ruta.ruta_salida_dto import RutaSalidaDTO
from models.dto.ruta.ruta_update_dto import RutaUpdateDTO
from models.entity.estacion_entity import EstacionEntity
from models.entity.ruta_entity import RutaEntity
from models.mappers.ruta.ruta_mapper import RutaMapper


class RutaService:
    def __init__(
        self,
        repository: RutaRepository | None = None,
        contador_service: ContadorService | None = None,
        estacion_repository: EstacionRepository | None = None,
    ) -> None:
        self.repository = repository if repository is not None else RutaRepository()
        self.contador_service = (
            contador_service if contador_service is not None else contador_para(self.repository)
        )
        self.estacion_repository = (
            estacion_repository if estacion_repository is not None
            else repositorio_relacionado(self.repository, EstacionRepository)
        )

    def _resolver_estaciones(self, dto: RutaEntradaDTO) -> dict[int, EstacionEntity]:
        return {
            estacion_id: obtener_entidad(
                self.estacion_repository, estacion_id, EstacionEntity
            )
            for estacion_id in dict.fromkeys(trayecto.estacion_id for trayecto in dto.trayectos)
        }

    def crear_ruta(self, dto: RutaEntradaDTO) -> RutaSalidaDTO:
        estaciones_por_id = self._resolver_estaciones(dto)
        entity_id = self.contador_service.obtenerSiguienteId(self.repository.collection.name)
        ruta = RutaMapper.toEntity(
            dto, entity_id=entity_id, estaciones_por_id=estaciones_por_id
        )
        saved = self.repository.create(to_document(ruta))
        return RutaMapper.toResponseDTO(from_document(RutaEntity, saved))

    def listar_rutas(self, limit: int = 100, offset: int = 0) -> list[RutaSalidaDTO]:
        return RutaMapper.toResponseDTOList([
            from_document(RutaEntity, item)
            for item in self.repository.findAll(limit=limit, offset=offset)
        ])

    def obtener_ruta(self, entity_id: int) -> RutaSalidaDTO | None:
        item = self.repository.findById(entity_id)
        return (
            RutaMapper.toResponseDTO(from_document(RutaEntity, item))
            if item is not None else None
        )

    def actualizar_ruta(self, entity_id: int, dto: RutaUpdateDTO) -> RutaSalidaDTO | None:
        if self.repository.findById(entity_id) is None:
            return None
        estaciones_por_id = self._resolver_estaciones(dto)
        ruta = RutaMapper.toEntity(
            dto, entity_id=entity_id, estaciones_por_id=estaciones_por_id
        )
        saved = self.repository.update(entity_id, to_document(ruta))
        return (
            RutaMapper.toResponseDTO(from_document(RutaEntity, saved))
            if saved is not None else None
        )

    def eliminar_ruta(self, entity_id: int) -> bool:
        return self.repository.delete(entity_id)
