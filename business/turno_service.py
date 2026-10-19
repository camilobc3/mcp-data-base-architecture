from typing import Any
from data.turno_repository import TurnoRepository
from models.dto.turno_dto import Turno, TurnoCreate, TurnoUpdate
from models.mapper.turno_mapper import TurnoMapper


class TurnoService:
    def __init__(self, repository: TurnoRepository | None = None) -> None:
        self.repository = repository or TurnoRepository()

    def crear_turno(self, dto: TurnoCreate) -> Turno:
        if self.repository.findById(dto.id) is not None:
            raise ValueError(f"El turno con id {dto.id} ya existe")
        turno = TurnoMapper.to_entity(dto)
        saved = self.repository.save({
            "_id": turno._id,
            "conductor_id": turno.conductor_id,
            "ruta_id": turno.ruta_id,
            "vehiculo_id": turno.vehiculo_id,
            "fechahorainicio": turno.fechahorainicio,
            "fechahorafin": turno.fechahorafin,
            "tipo": turno.tipo,
            "conductor": turno.conductor,
            "vehiculo": turno.vehiculo,
            "ruta": turno.ruta,
        })
        return TurnoMapper.to_response_dto(saved)

    def listar_turnos(self) -> list[Turno]:
        return [TurnoMapper.to_response_dto(item) for item in self.repository.findAll()]

    def obtener_turno(self, entity_id: int) -> Turno | None:
        item = self.repository.findById(entity_id)
        return TurnoMapper.to_response_dto(item) if item is not None else None

    def actualizar_turno(self, entity_id: int, dto: TurnoUpdate) -> Turno | None:
        current = self.repository.findById(entity_id)
        if current is None:
            return None
        changes = dto.model_dump(exclude_unset=True, exclude_none=True)
        updated: dict[str, Any] = {**current, **changes, "_id": entity_id}
        validated = Turno.model_validate(updated)
        saved = self.repository.save(validated.model_dump(by_alias=True))
        return TurnoMapper.to_response_dto(saved)

    def eliminar_turno(self, entity_id: int) -> bool:
        return self.repository.delete(entity_id)
