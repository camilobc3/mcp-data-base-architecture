from typing import Any
from data.mecanico_repository import MecanicoRepository
from models.dto.mecanico_dto import Mecanico, MecanicoCreate, MecanicoUpdate
from models.mapper.mecanico_mapper import MecanicoMapper


class MecanicoService:
    def __init__(self, repository: MecanicoRepository | None = None) -> None:
        self.repository = repository or MecanicoRepository()

    def crear_mecanico(self, dto: MecanicoCreate) -> Mecanico:
        if self.repository.findById(dto.id) is not None:
            raise ValueError(f"El mecánico con id {dto.id} ya existe")
        mecanico = MecanicoMapper.to_entity(dto)
        saved = self.repository.save({
            "_id": mecanico._id,
            "nombre": mecanico.nombre,
            "especialidad": mecanico.especialidad,
            "tipo_documento": mecanico.tipo_documento,
            "documento": mecanico.documento,
            "email": mecanico.email,
            "telefono": mecanico.telefono,
        })
        return MecanicoMapper.to_response_dto(saved)

    def listar_mecanicos(self) -> list[Mecanico]:
        return [MecanicoMapper.to_response_dto(item) for item in self.repository.findAll()]

    def obtener_mecanico(self, entity_id: int) -> Mecanico | None:
        item = self.repository.findById(entity_id)
        return MecanicoMapper.to_response_dto(item) if item is not None else None

    def actualizar_mecanico(self, entity_id: int, dto: MecanicoUpdate) -> Mecanico | None:
        current = self.repository.findById(entity_id)
        if current is None:
            return None
        changes = dto.model_dump(exclude_unset=True, exclude_none=True)
        updated: dict[str, Any] = {**current, **changes, "_id": entity_id}
        validated = Mecanico.model_validate(updated)
        saved = self.repository.save(validated.model_dump(by_alias=True))
        return MecanicoMapper.to_response_dto(saved)

    def eliminar_mecanico(self, entity_id: int) -> bool:
        return self.repository.delete(entity_id)
