from typing import Any
from data.conductor_repository import ConductorRepository
from models.dto.conductor_dto import Conductor, ConductorCreate, ConductorUpdate
from models.mapper.conductor_mapper import ConductorMapper


class ConductorService:
    def __init__(self, repository: ConductorRepository | None = None) -> None:
        self.repository = repository or ConductorRepository()

    def crear_conductor(self, dto: ConductorCreate) -> Conductor:
        if self.repository.findById(dto.id) is not None:
            raise ValueError(f"El conductor con id {dto.id} ya existe")
        conductor = ConductorMapper.to_entity(dto)
        saved = self.repository.save({
            "_id": conductor._id,
            "nombre": conductor.nombre,
            "licencia": conductor.licencia,
            "tipo_documento": conductor.tipo_documento,
            "documento": conductor.documento,
            "email": conductor.email,
            "telefono": conductor.telefono,
        })
        return ConductorMapper.to_response_dto(saved)

    def listar_conductores(self) -> list[Conductor]:
        return [ConductorMapper.to_response_dto(item) for item in self.repository.findAll()]

    def obtener_conductor(self, entity_id: int) -> Conductor | None:
        item = self.repository.findById(entity_id)
        return ConductorMapper.to_response_dto(item) if item is not None else None

    def actualizar_conductor(self, entity_id: int, dto: ConductorUpdate) -> Conductor | None:
        current = self.repository.findById(entity_id)
        if current is None:
            return None
        changes = dto.model_dump(exclude_unset=True, exclude_none=True)
        updated: dict[str, Any] = {**current, **changes, "_id": entity_id}
        validated = Conductor.model_validate(updated)
        saved = self.repository.save(validated.model_dump(by_alias=True))
        return ConductorMapper.to_response_dto(saved)

    def eliminar_conductor(self, entity_id: int) -> bool:
        return self.repository.delete(entity_id)
