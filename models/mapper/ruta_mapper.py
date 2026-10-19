from models.dto.ruta_dto import Ruta, RutaCreate
from models.entity.ruta_entity import RutaEntity

from ._mapper_utils import model_data


class RutaMapper:
    @staticmethod
    def to_entity(dto: RutaCreate) -> RutaEntity:
        data = dto.model_dump(by_alias=True)
        data["horarios"] = [model_data(horario) for horario in dto.horarios]
        data["trayectos"] = [model_data(trayecto) for trayecto in dto.trayectos]
        data["tarifas"] = [model_data(tarifa) for tarifa in dto.tarifas]
        return RutaEntity(**data)

    @staticmethod
    def to_response_dto(entity: RutaEntity) -> Ruta:
        return Ruta.model_validate(entity)
