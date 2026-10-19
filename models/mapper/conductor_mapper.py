from models.dto.conductor_dto import Conductor, ConductorCreate
from models.entity.conductor_entity import ConductorEntity


class ConductorMapper:
    @staticmethod
    def to_entity(dto: ConductorCreate) -> ConductorEntity:
        return ConductorEntity(**dto.model_dump(by_alias=True))

    @staticmethod
    def to_response_dto(entity: ConductorEntity) -> Conductor:
        return Conductor.model_validate(entity)
