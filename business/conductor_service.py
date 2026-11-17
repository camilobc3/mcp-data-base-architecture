from business._service_utils import contador_para
from business.contador_service import ContadorService
from data.conductor_repository import ConductorRepository
from data.entity_document import from_document, to_document
from models.dto.conductor.conductor_entrada_dto import ConductorEntradaDTO
from models.dto.conductor.conductor_salida_dto import ConductorSalidaDTO
from models.dto.conductor.conductor_update_dto import ConductorUpdateDTO
from models.entity.conductor_entity import ConductorEntity
from models.mappers.conductor.conductor_mapper import ConductorMapper


class ConductorService:
    def __init__(
        self,
        repository: ConductorRepository | None = None,
        contador_service: ContadorService | None = None,
    ) -> None:
        self.repository = repository if repository is not None else ConductorRepository()
        self.contador_service = (
            contador_service if contador_service is not None else contador_para(self.repository)
        )

    def crear_conductor(self, dto: ConductorEntradaDTO) -> ConductorSalidaDTO:
        entity_id = self.contador_service.obtenerSiguienteId(self.repository.collection.name)
        conductor = ConductorMapper.toEntity(dto, entity_id=entity_id)
        saved = self.repository.create(to_document(conductor))
        return ConductorMapper.toResponseDTO(from_document(ConductorEntity, saved))

    def listar_conductores(self, limit: int = 100, offset: int = 0) -> list[ConductorSalidaDTO]:
        return ConductorMapper.toResponseDTOList([
            from_document(ConductorEntity, item)
            for item in self.repository.findAll(limit=limit, offset=offset)
        ])

    def obtener_conductor(self, entity_id: int) -> ConductorSalidaDTO | None:
        item = self.repository.findById(entity_id)
        return (
            ConductorMapper.toResponseDTO(from_document(ConductorEntity, item))
            if item is not None else None
        )

    def actualizar_conductor(
        self, entity_id: int, dto: ConductorUpdateDTO
    ) -> ConductorSalidaDTO | None:
        if self.repository.findById(entity_id) is None:
            return None
        conductor = ConductorMapper.toEntity(dto, entity_id=entity_id)
        saved = self.repository.update(entity_id, to_document(conductor))
        return (
            ConductorMapper.toResponseDTO(from_document(ConductorEntity, saved))
            if saved is not None else None
        )

    def eliminar_conductor(self, entity_id: int) -> bool:
        return self.repository.delete(entity_id)
