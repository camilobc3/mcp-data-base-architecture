from typing import Any
from data.vendedor_repository import VendedorRepository
from models.dto.vendedor_dto import Vendedor, VendedorCreate, VendedorUpdate
from models.mapper.vendedor_mapper import VendedorMapper


class VendedorService:
    def __init__(self, repository: VendedorRepository | None = None) -> None:
        self.repository = repository or VendedorRepository()

    def crear_vendedor(self, dto: VendedorCreate) -> Vendedor:
        if self.repository.findById(dto.id) is not None:
            raise ValueError(f"El vendedor con id {dto.id} ya existe")
        vendedor = VendedorMapper.to_entity(dto)
        saved = self.repository.save({
            "_id": vendedor._id,
            "nombre": vendedor.nombre,
            "tipo_documento": vendedor.tipo_documento,
            "documento": vendedor.documento,
            "email": vendedor.email,
            "telefono": vendedor.telefono,
        })
        return VendedorMapper.to_response_dto(saved)

    def listar_vendedores(self) -> list[Vendedor]:
        return [VendedorMapper.to_response_dto(item) for item in self.repository.findAll()]

    def obtener_vendedor(self, entity_id: int) -> Vendedor | None:
        item = self.repository.findById(entity_id)
        return VendedorMapper.to_response_dto(item) if item is not None else None

    def actualizar_vendedor(self, entity_id: int, dto: VendedorUpdate) -> Vendedor | None:
        current = self.repository.findById(entity_id)
        if current is None:
            return None
        changes = dto.model_dump(exclude_unset=True, exclude_none=True)
        updated: dict[str, Any] = {**current, **changes, "_id": entity_id}
        validated = Vendedor.model_validate(updated)
        saved = self.repository.save(validated.model_dump(by_alias=True))
        return VendedorMapper.to_response_dto(saved)

    def eliminar_vendedor(self, entity_id: int) -> bool:
        return self.repository.delete(entity_id)
