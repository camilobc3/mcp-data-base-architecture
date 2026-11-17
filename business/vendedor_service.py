from business._service_utils import contador_para
from business.contador_service import ContadorService
from data.entity_document import from_document, to_document
from data.vendedor_repository import VendedorRepository
from models.dto.vendedor.vendedor_entrada_dto import VendedorEntradaDTO
from models.dto.vendedor.vendedor_salida_dto import VendedorSalidaDTO
from models.dto.vendedor.vendedor_update_dto import VendedorUpdateDTO
from models.entity.vendedor_entity import VendedorEntity
from models.mappers.vendedor.vendedor_mapper import VendedorMapper


class VendedorService:
    def __init__(
        self,
        repository: VendedorRepository | None = None,
        contador_service: ContadorService | None = None,
    ) -> None:
        self.repository = repository if repository is not None else VendedorRepository()
        self.contador_service = (
            contador_service if contador_service is not None else contador_para(self.repository)
        )

    def crear_vendedor(self, dto: VendedorEntradaDTO) -> VendedorSalidaDTO:
        entity_id = self.contador_service.obtenerSiguienteId(self.repository.collection.name)
        vendedor = VendedorMapper.toEntity(dto, entity_id=entity_id)
        saved = self.repository.create(to_document(vendedor))
        return VendedorMapper.toResponseDTO(from_document(VendedorEntity, saved))

    def listar_vendedores(self, limit: int = 100, offset: int = 0) -> list[VendedorSalidaDTO]:
        return VendedorMapper.toResponseDTOList([
            from_document(VendedorEntity, item)
            for item in self.repository.findAll(limit=limit, offset=offset)
        ])

    def obtener_vendedor(self, entity_id: int) -> VendedorSalidaDTO | None:
        item = self.repository.findById(entity_id)
        return (
            VendedorMapper.toResponseDTO(from_document(VendedorEntity, item))
            if item is not None else None
        )

    def actualizar_vendedor(
        self, entity_id: int, dto: VendedorUpdateDTO
    ) -> VendedorSalidaDTO | None:
        if self.repository.findById(entity_id) is None:
            return None
        vendedor = VendedorMapper.toEntity(dto, entity_id=entity_id)
        saved = self.repository.update(entity_id, to_document(vendedor))
        return (
            VendedorMapper.toResponseDTO(from_document(VendedorEntity, saved))
            if saved is not None else None
        )

    def eliminar_vendedor(self, entity_id: int) -> bool:
        return self.repository.delete(entity_id)
