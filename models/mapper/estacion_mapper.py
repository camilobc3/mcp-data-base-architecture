from models.dto.estacion_dto import Estacion, EstacionCreate
from models.entity.estacion_entity import EstacionEntity

from ._mapper_utils import model_data


class EstacionMapper:
    @staticmethod
    def to_entity(dto: EstacionCreate) -> EstacionEntity:
        data = dto.model_dump(by_alias=True)
        data["torniquetes"] = [
            model_data(torniquete) for torniquete in dto.torniquetes
        ]
        return EstacionEntity(**data)

    @staticmethod
    def to_response_dto(entity: EstacionEntity) -> Estacion:
        return Estacion.model_validate(entity)
