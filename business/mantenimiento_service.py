from typing import Any

from data.mantenimiento_repository import MantenimientoRepository
from models.dto.mantenimiento_dto import (
    Mantenimiento,
    MantenimientoCreate,
    MantenimientoUpdate,
)
from models.mapper.mantenimiento_mapper import MantenimientoMapper


class MantenimientoService:
    def __init__(self, repository: MantenimientoRepository | None = None) -> None:
        self.repository = repository or MantenimientoRepository()

    def crear_mantenimiento(self, dto: MantenimientoCreate) -> Mantenimiento:
        if self.repository.findById(dto.id) is not None:
            raise ValueError(f"El mantenimiento con id {dto.id} ya existe")
        mantenimiento = MantenimientoMapper.to_entity(dto)
        saved = self.repository.save({
            "_id": mantenimiento._id,
            "mecanico_id": mantenimiento.mecanico_id,
            "vehiculo_id": mantenimiento.vehiculo_id,
            "vehiculo": mantenimiento.vehiculo,
            "mecanico": mantenimiento.mecanico,
            "fecha": mantenimiento.fecha,
            "tipo_mantenimiento": mantenimiento.tipo_mantenimiento,
            "descripcion": mantenimiento.descripcion,
            "costo_total": mantenimiento.costo_total,
            "estado": mantenimiento.estado,
            "proximo_mantenimiento": mantenimiento.proximo_mantenimiento,
            "repuestos": mantenimiento.repuestos,
        })
        return MantenimientoMapper.to_response_dto(saved)

    def listar_mantenimientos(self) -> list[Mantenimiento]:
        return [
            MantenimientoMapper.to_response_dto(item)
            for item in self.repository.findAll()
        ]

    def obtener_mantenimiento(self, entity_id: int) -> Mantenimiento | None:
        item = self.repository.findById(entity_id)
        return MantenimientoMapper.to_response_dto(item) if item is not None else None

    def actualizar_mantenimiento(
        self, entity_id: int, dto: MantenimientoUpdate
    ) -> Mantenimiento | None:
        current = self.repository.findById(entity_id)
        if current is None:
            return None
        changes = dto.model_dump(exclude_unset=True, exclude_none=True)
        updated: dict[str, Any] = {**current, **changes, "_id": entity_id}
        validated = Mantenimiento.model_validate(updated)
        saved = self.repository.save(validated.model_dump(by_alias=True))
        return MantenimientoMapper.to_response_dto(saved)

    def eliminar_mantenimiento(self, entity_id: int) -> bool:
        return self.repository.delete(entity_id)
