from typing import Any
from data.recarga_repository import RecargaRepository
from models.dto.recarga_dto import Recarga, RecargaCreate, RecargaUpdate
from models.mapper.recarga_mapper import RecargaMapper


class RecargaService:
    def __init__(self, repository: RecargaRepository | None = None) -> None:
        self.repository = repository or RecargaRepository()

    def crear_recarga(self, dto: RecargaCreate) -> Recarga:
        if self.repository.findById(dto.id) is not None:
            raise ValueError(f"La recarga con id {dto.id} ya existe")
        recarga = RecargaMapper.to_entity(dto)
        saved = self.repository.save({
            "_id": recarga._id,
            "vendedor_id": recarga.vendedor_id,
            "estacion_id": recarga.estacion_id,
            "tarjeta_id": recarga.tarjeta_id,
            "tarjeta": recarga.tarjeta,
            "vendedor": recarga.vendedor,
            "fecha_hora": recarga.fecha_hora,
            "monto": recarga.monto,
            "forma_pago": recarga.forma_pago,
            "estacion": recarga.estacion,
        })
        return RecargaMapper.to_response_dto(saved)

    def listar_recargas(self) -> list[Recarga]:
        return [RecargaMapper.to_response_dto(item) for item in self.repository.findAll()]

    def obtener_recarga(self, entity_id: int) -> Recarga | None:
        item = self.repository.findById(entity_id)
        return RecargaMapper.to_response_dto(item) if item is not None else None

    def actualizar_recarga(self, entity_id: int, dto: RecargaUpdate) -> Recarga | None:
        current = self.repository.findById(entity_id)
        if current is None:
            return None
        changes = dto.model_dump(exclude_unset=True, exclude_none=True)
        updated: dict[str, Any] = {**current, **changes, "_id": entity_id}
        validated = Recarga.model_validate(updated)
        saved = self.repository.save(validated.model_dump(by_alias=True))
        return RecargaMapper.to_response_dto(saved)

    def eliminar_recarga(self, entity_id: int) -> bool:
        return self.repository.delete(entity_id)
