from models.dto.recarga_dto import Recarga, RecargaCreate
from models.entity.recarga_entity import RecargaEntity

from ._mapper_utils import related_data


class RecargaMapper:
    @staticmethod
    def to_entity(dto: RecargaCreate) -> RecargaEntity:
        data = dto.model_dump(by_alias=True)
        return RecargaEntity(
            **data,
            tarjeta={},
            vendedor={},
            estacion={},
        )

    @staticmethod
    def to_response_dto(entity: RecargaEntity) -> Recarga:
        data = {
            "_id": entity._id,
            "vendedor_id": entity.vendedor_id,
            "estacion_id": entity.estacion_id,
            "tarjeta_id": entity.tarjeta_id,
            "fecha_hora": entity.fecha_hora,
            "monto": entity.monto,
            "forma_pago": entity.forma_pago,
        }
        if entity.tarjeta:
            data["tarjeta"] = entity.tarjeta
        if entity.vendedor:
            data["vendedor"] = entity.vendedor
        estacion = related_data(entity.estacion)
        if estacion is not None and "estacion_id" in estacion and "nombre" in estacion:
            data["estacion"] = estacion
        return Recarga.model_validate(data)
