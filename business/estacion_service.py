from typing import Any
from data.estacion_repository import EstacionRepository
from models.dto.estacion_dto import Estacion, EstacionCreate, EstacionUpdate
from models.mapper.estacion_mapper import EstacionMapper


class EstacionService:
    def __init__(self, repository: EstacionRepository | None = None) -> None:
        self.repository = repository or EstacionRepository()

    def crear_estacion(self, dto: EstacionCreate) -> Estacion:
        if self.repository.findById(dto.id) is not None:
            raise ValueError(f"La estación con id {dto.id} ya existe")
        estacion = EstacionMapper.to_entity(dto)
        saved = self.repository.save({
            "_id": estacion._id,
            "nombre": estacion.nombre,
            "direccion": estacion.direccion,
            "ubicacion": estacion.ubicacion,
            "tiene_accesibilidad": estacion.tiene_accesibilidad,
            "estado": estacion.estado,
            "torniquetes": estacion.torniquetes,
        })
        return EstacionMapper.to_response_dto(saved)

    def listar_estaciones(self) -> list[Estacion]:
        return [EstacionMapper.to_response_dto(item) for item in self.repository.findAll()]

    def obtener_estacion(self, entity_id: str) -> Estacion | None:
        item = self.repository.findById(entity_id)
        return EstacionMapper.to_response_dto(item) if item is not None else None

    def actualizar_estacion(self, entity_id: str, dto: EstacionUpdate) -> Estacion | None:
        current = self.repository.findById(entity_id)
        if current is None:
            return None
        changes = dto.model_dump(exclude_unset=True, exclude_none=True)
        updated: dict[str, Any] = {**current, **changes, "_id": entity_id}
        validated = Estacion.model_validate(updated)
        saved = self.repository.save(validated.model_dump(by_alias=True))
        return EstacionMapper.to_response_dto(saved)

    def eliminar_estacion(self, entity_id: str) -> bool:
        return self.repository.delete(entity_id)
