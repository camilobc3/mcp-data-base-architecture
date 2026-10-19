from typing import Any
from data.vehiculo_repository import VehiculoRepository
from models.dto.vehiculo_dto import Vehiculo, VehiculoCreate, VehiculoUpdate
from models.mapper.vehiculo_mapper import VehiculoMapper


class VehiculoService:
    def __init__(self, repository: VehiculoRepository | None = None) -> None:
        self.repository = repository or VehiculoRepository()

    def crear_vehiculo(self, dto: VehiculoCreate) -> Vehiculo:
        if self.repository.findById(dto.id) is not None:
            raise ValueError(f"El vehículo con id {dto.id} ya existe")
        vehiculo = VehiculoMapper.to_entity(dto)
        saved = self.repository.save({
            "_id": vehiculo._id,
            "modelo": vehiculo.modelo,
            "marca": vehiculo.marca,
            "a_fabricacion": vehiculo.a_fabricacion,
            "capacidad_max": vehiculo.capacidad_max,
            "estado": vehiculo.estado,
            "tipo_vehiculo": vehiculo.tipo_vehiculo,
            "detalles_especificos": vehiculo.detalles_especificos,
        })
        return VehiculoMapper.to_response_dto(saved)

    def listar_vehiculos(self) -> list[Vehiculo]:
        return [VehiculoMapper.to_response_dto(item) for item in self.repository.findAll()]

    def obtener_vehiculo(self, entity_id: int) -> Vehiculo | None:
        item = self.repository.findById(entity_id)
        return VehiculoMapper.to_response_dto(item) if item is not None else None

    def actualizar_vehiculo(self, entity_id: int, dto: VehiculoUpdate) -> Vehiculo | None:
        current = self.repository.findById(entity_id)
        if current is None:
            return None
        changes = dto.model_dump(exclude_unset=True, exclude_none=True)
        updated: dict[str, Any] = {**current, **changes, "_id": entity_id}
        validated = Vehiculo.model_validate(updated)
        saved = self.repository.save(validated.model_dump(by_alias=True))
        return VehiculoMapper.to_response_dto(saved)

    def eliminar_vehiculo(self, entity_id: int) -> bool:
        return self.repository.delete(entity_id)
