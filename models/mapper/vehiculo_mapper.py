from models.dto.vehiculo_dto import Vehiculo, VehiculoCreate
from models.entity.vehiculo_entity import VehiculoEntity

from ._mapper_utils import model_data


class VehiculoMapper:
    @staticmethod
    def to_entity(dto: VehiculoCreate) -> VehiculoEntity:
        data = dto.model_dump(by_alias=True)
        data["detalles_especificos"] = model_data(dto.detalles_especificos)
        return VehiculoEntity(**data)

    @staticmethod
    def to_response_dto(entity: VehiculoEntity) -> Vehiculo:
        return Vehiculo.model_validate(entity)
