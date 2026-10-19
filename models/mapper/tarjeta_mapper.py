from models.dto.tarjeta_dto import Tarjeta, TarjetaCreate
from models.entity.tarjeta_entity import TarjetaEntity

from ._mapper_utils import related_data


class TarjetaMapper:
    @staticmethod
    def to_entity(dto: TarjetaCreate) -> TarjetaEntity:
        data = dto.model_dump(by_alias=True)
        return TarjetaEntity(**data, usuario={})

    @staticmethod
    def to_response_dto(entity: TarjetaEntity) -> Tarjeta:
        data = {
            "_id": entity._id,
            "usuario_id": entity.usuario_id,
            "tipo_usuario": entity.tipo_usuario,
            "saldo": entity.saldo,
            "fecha_emision": entity.fecha_emision,
            "fecha_vencimiento": entity.fecha_vencimiento,
            "estado": entity.estado,
        }
        usuario = related_data(entity.usuario)
        if usuario is not None and "_id" in usuario and "nombre" in usuario:
            data["usuario"] = usuario
        return Tarjeta.model_validate(data)
