from models.dto.uso_tarjeta_dto import UsoTarjeta, UsoTarjetaCreate
from models.entity.uso_tarjeta_entity import UsoTarjetaEntity

from ._mapper_utils import model_data, related_data


class UsoTarjetaMapper:
    @staticmethod
    def to_entity(dto: UsoTarjetaCreate) -> UsoTarjetaEntity:
        data = dto.model_dump(by_alias=True)
        data["torniquete"] = model_data(dto.torniquete)
        return UsoTarjetaEntity(**data, tarjeta={})

    @staticmethod
    def to_response_dto(entity: UsoTarjetaEntity) -> UsoTarjeta:
        data = {
            "_id": entity._id,
            "tarjeta_id": entity.tarjeta_id,
            "fecha_hora": entity.fecha_hora,
            "monto_descontado": entity.monto_descontado,
            "saldo_resultante": entity.saldo_resultante,
            "torniquete": entity.torniquete,
        }
        tarjeta = related_data(entity.tarjeta)
        if tarjeta is not None and "_id" in tarjeta:
            data["tarjeta"] = tarjeta
        return UsoTarjeta.model_validate(data)
