from typing import Any
from data.ruta_repository import RutaRepository
from models.dto.ruta_dto import Ruta, RutaCreate, RutaUpdate
from models.mapper.ruta_mapper import RutaMapper


class RutaService:
    def __init__(self, repository: RutaRepository | None = None) -> None:
        self.repository = repository or RutaRepository()

    def crear_ruta(self, dto: RutaCreate) -> Ruta:
        if self.repository.findById(dto.id) is not None:
            raise ValueError(f"La ruta con id {dto.id} ya existe")
        ruta = RutaMapper.to_entity(dto)
        saved = self.repository.save({
            "_id": ruta._id,
            "estacion_id": ruta.estacion_id,
            "nombre": ruta.nombre,
            "modalidad": ruta.modalidad,
            "descripcion": ruta.descripcion,
            "estado": ruta.estado,
            "distancia_km": ruta.distancia_km,
            "horarios": ruta.horarios,
            "trayectos": ruta.trayectos,
            "tarifas": ruta.tarifas,
        })
        return RutaMapper.to_response_dto(saved)

    def listar_rutas(self) -> list[Ruta]:
        return [RutaMapper.to_response_dto(item) for item in self.repository.findAll()]

    def obtener_ruta(self, entity_id: int) -> Ruta | None:
        item = self.repository.findById(entity_id)
        return RutaMapper.to_response_dto(item) if item is not None else None

    def actualizar_ruta(self, entity_id: int, dto: RutaUpdate) -> Ruta | None:
        current = self.repository.findById(entity_id)
        if current is None:
            return None
        changes = dto.model_dump(exclude_unset=True, exclude_none=True)
        updated: dict[str, Any] = {**current, **changes, "_id": entity_id}
        validated = Ruta.model_validate(updated)
        saved = self.repository.save(validated.model_dump(by_alias=True))
        return RutaMapper.to_response_dto(saved)

    def eliminar_ruta(self, entity_id: int) -> bool:
        return self.repository.delete(entity_id)
