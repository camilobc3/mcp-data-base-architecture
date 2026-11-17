from business._service_utils import contador_para
from business.contador_service import ContadorService
from data.entity_document import from_document, to_document
from data.estacion_repository import EstacionRepository
from models.dto.estacion.estacion_entrada_dto import EstacionEntradaDTO
from models.dto.estacion.estacion_salida_dto import EstacionSalidaDTO
from models.dto.estacion.estacion_update_dto import EstacionUpdateDTO
from models.entity.estacion_entity import EstacionEntity
from models.mappers.estacion.estacion_mapper import EstacionMapper


class EstacionService:
    def __init__(
        self,
        repository: EstacionRepository | None = None,
        contador_service: ContadorService | None = None,
    ) -> None:
        self.repository = repository if repository is not None else EstacionRepository()
        self.contador_service = (
            contador_service if contador_service is not None else contador_para(self.repository)
        )

    @staticmethod
    def _validar_torniquetes(dto: EstacionEntradaDTO) -> None:
        ids = [torniquete.torniquete_id for torniquete in dto.torniquetes]
        if len(ids) != len(set(ids)):
            raise ValueError("Los torniquete_id de una estacion no pueden estar duplicados")

    def crear_estacion(self, dto: EstacionEntradaDTO) -> EstacionSalidaDTO:
        self._validar_torniquetes(dto)
        entity_id = self.contador_service.obtenerSiguienteId(self.repository.collection.name)
        estacion = EstacionMapper.toEntity(dto, entity_id=entity_id)
        saved = self.repository.create(to_document(estacion))
        return EstacionMapper.toResponseDTO(from_document(EstacionEntity, saved))

    def listar_estaciones(self, limit: int = 100, offset: int = 0) -> list[EstacionSalidaDTO]:
        return EstacionMapper.toResponseDTOList([
            from_document(EstacionEntity, item)
            for item in self.repository.findAll(limit=limit, offset=offset)
        ])

    def obtener_estacion(self, entity_id: int) -> EstacionSalidaDTO | None:
        item = self.repository.findById(entity_id)
        return (
            EstacionMapper.toResponseDTO(from_document(EstacionEntity, item))
            if item is not None else None
        )

    def actualizar_estacion(
        self, entity_id: int, dto: EstacionUpdateDTO
    ) -> EstacionSalidaDTO | None:
        if self.repository.findById(entity_id) is None:
            return None
        self._validar_torniquetes(dto)
        estacion = EstacionMapper.toEntity(dto, entity_id=entity_id)
        saved = self.repository.update(entity_id, to_document(estacion))
        return (
            EstacionMapper.toResponseDTO(from_document(EstacionEntity, saved))
            if saved is not None else None
        )

    def eliminar_estacion(self, entity_id: int) -> bool:
        return self.repository.delete(entity_id)
