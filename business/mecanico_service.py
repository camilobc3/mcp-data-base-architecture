from business._service_utils import contador_para
from business.contador_service import ContadorService
from data.entity_document import from_document, to_document
from data.mecanico_repository import MecanicoRepository
from models.dto.mecanico.mecanico_entrada_dto import MecanicoEntradaDTO
from models.dto.mecanico.mecanico_salida_dto import MecanicoSalidaDTO
from models.dto.mecanico.mecanico_update_dto import MecanicoUpdateDTO
from models.entity.mecanico_entity import MecanicoEntity
from models.mappers.mecanico.mecanico_mapper import MecanicoMapper


class MecanicoService:
    def __init__(
        self,
        repository: MecanicoRepository | None = None,
        contador_service: ContadorService | None = None,
    ) -> None:
        self.repository = repository if repository is not None else MecanicoRepository()
        self.contador_service = (
            contador_service if contador_service is not None else contador_para(self.repository)
        )

    def crear_mecanico(self, dto: MecanicoEntradaDTO) -> MecanicoSalidaDTO:
        entity_id = self.contador_service.obtenerSiguienteId(self.repository.collection.name)
        mecanico = MecanicoMapper.toEntity(dto, entity_id=entity_id)
        saved = self.repository.create(to_document(mecanico))
        return MecanicoMapper.toResponseDTO(from_document(MecanicoEntity, saved))

    def listar_mecanicos(self, limit: int = 100, offset: int = 0) -> list[MecanicoSalidaDTO]:
        return MecanicoMapper.toResponseDTOList([
            from_document(MecanicoEntity, item)
            for item in self.repository.findAll(limit=limit, offset=offset)
        ])

    def obtener_mecanico(self, entity_id: int) -> MecanicoSalidaDTO | None:
        item = self.repository.findById(entity_id)
        return (
            MecanicoMapper.toResponseDTO(from_document(MecanicoEntity, item))
            if item is not None else None
        )

    def actualizar_mecanico(
        self, entity_id: int, dto: MecanicoUpdateDTO
    ) -> MecanicoSalidaDTO | None:
        if self.repository.findById(entity_id) is None:
            return None
        mecanico = MecanicoMapper.toEntity(dto, entity_id=entity_id)
        saved = self.repository.update(entity_id, to_document(mecanico))
        return (
            MecanicoMapper.toResponseDTO(from_document(MecanicoEntity, saved))
            if saved is not None else None
        )

    def eliminar_mecanico(self, entity_id: int) -> bool:
        return self.repository.delete(entity_id)
