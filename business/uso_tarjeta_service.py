from typing import Any
from data.uso_tarjeta_repository import UsoTarjetaRepository
from models.dto.uso_tarjeta_dto import UsoTarjeta, UsoTarjetaCreate, UsoTarjetaUpdate
from models.mapper.uso_tarjeta_mapper import UsoTarjetaMapper


class UsoTarjetaService:
    def __init__(self, repository: UsoTarjetaRepository | None = None) -> None:
        self.repository = repository or UsoTarjetaRepository()

    def crear_uso_tarjeta(self, dto: UsoTarjetaCreate) -> UsoTarjeta:
        if self.repository.findById(dto.id) is not None:
            raise ValueError(f"El uso de tarjeta con id {dto.id} ya existe")
        uso = UsoTarjetaMapper.to_entity(dto)
        saved = self.repository.save({
            "_id": uso._id,
            "tarjeta_id": uso.tarjeta_id,
            "tarjeta": uso.tarjeta,
            "fecha_hora": uso.fecha_hora,
            "monto_descontado": uso.monto_descontado,
            "saldo_resultante": uso.saldo_resultante,
            "torniquete": uso.torniquete,
        })
        return UsoTarjetaMapper.to_response_dto(saved)

    def listar_usos_tarjeta(self) -> list[UsoTarjeta]:
        return [
            UsoTarjetaMapper.to_response_dto(item)
            for item in self.repository.findAll()
        ]

    def obtener_uso_tarjeta(self, entity_id: int) -> UsoTarjeta | None:
        item = self.repository.findById(entity_id)
        return UsoTarjetaMapper.to_response_dto(item) if item is not None else None

    def actualizar_uso_tarjeta(
        self, entity_id: int, dto: UsoTarjetaUpdate
    ) -> UsoTarjeta | None:
        current = self.repository.findById(entity_id)
        if current is None:
            return None
        changes = dto.model_dump(exclude_unset=True, exclude_none=True)
        updated: dict[str, Any] = {**current, **changes, "_id": entity_id}
        validated = UsoTarjeta.model_validate(updated)
        saved = self.repository.save(validated.model_dump(by_alias=True))
        return UsoTarjetaMapper.to_response_dto(saved)

    def eliminar_uso_tarjeta(self, entity_id: int) -> bool:
        return self.repository.delete(entity_id)
