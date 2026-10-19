from models.dto.mecanico_dto import Mecanico, MecanicoCreate
from models.entity.mecanico_entity import MecanicoEntity


class MecanicoMapper:
    @staticmethod
    def to_entity(dto: MecanicoCreate) -> MecanicoEntity:
        return MecanicoEntity(**dto.model_dump(by_alias=True))

    @staticmethod
    def to_response_dto(entity: MecanicoEntity) -> Mecanico:
        return Mecanico.model_validate(entity)
