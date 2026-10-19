from typing import Any
from data.tarjeta_repository import TarjetaRepository
from models.dto.tarjeta_dto import Tarjeta, TarjetaCreate, TarjetaUpdate
from models.mapper.tarjeta_mapper import TarjetaMapper


class TarjetaService:
    def __init__(self, repository: TarjetaRepository | None = None) -> None:
        self.repository = repository or TarjetaRepository()

    def crear_tarjeta(self, dto: TarjetaCreate) -> Tarjeta:
        if self.repository.findById(dto.id) is not None:
            raise ValueError(f"La tarjeta con id {dto.id} ya existe")
        tarjeta = TarjetaMapper.to_entity(dto)
        saved = self.repository.save({
            "_id": tarjeta._id,
            "usuario_id": tarjeta.usuario_id,
            "tipo_usuario": tarjeta.tipo_usuario,
            "saldo": tarjeta.saldo,
            "fecha_emision": tarjeta.fecha_emision,
            "fecha_vencimiento": tarjeta.fecha_vencimiento,
            "estado": tarjeta.estado,
            "usuario": tarjeta.usuario,
        })
        return TarjetaMapper.to_response_dto(saved)

    def listar_tarjetas(self) -> list[Tarjeta]:
        return [TarjetaMapper.to_response_dto(item) for item in self.repository.findAll()]

    def obtener_tarjeta(self, entity_id: int) -> Tarjeta | None:
        item = self.repository.findById(entity_id)
        return TarjetaMapper.to_response_dto(item) if item is not None else None

    def actualizar_tarjeta(self, entity_id: int, dto: TarjetaUpdate) -> Tarjeta | None:
        current = self.repository.findById(entity_id)
        if current is None:
            return None
        changes = dto.model_dump(exclude_unset=True, exclude_none=True)
        updated: dict[str, Any] = {**current, **changes, "_id": entity_id}
        validated = Tarjeta.model_validate(updated)
        saved = self.repository.save(validated.model_dump(by_alias=True))
        return TarjetaMapper.to_response_dto(saved)

    def eliminar_tarjeta(self, entity_id: int) -> bool:
        return self.repository.delete(entity_id)
