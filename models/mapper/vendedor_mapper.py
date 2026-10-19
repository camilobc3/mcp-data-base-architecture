from models.dto.vendedor_dto import Vendedor, VendedorCreate
from models.entity.vendedor_entity import VendedorEntity


class VendedorMapper:
    @staticmethod
    def to_entity(dto: VendedorCreate) -> VendedorEntity:
        return VendedorEntity(**dto.model_dump(by_alias=True))

    @staticmethod
    def to_response_dto(entity: VendedorEntity) -> Vendedor:
        return Vendedor.model_validate(entity)
