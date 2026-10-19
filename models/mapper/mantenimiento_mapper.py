from models.dto.mantenimiento_dto import Mantenimiento, MantenimientoCreate
from models.entity.mantenimiento_entity import MantenimientoEntity

from ._mapper_utils import model_data


class MantenimientoMapper:
    @staticmethod
    def to_entity(dto: MantenimientoCreate) -> MantenimientoEntity:
        data = dto.model_dump(by_alias=True)
        data["repuestos"] = [model_data(repuesto) for repuesto in dto.repuestos]
        return MantenimientoEntity(**data, vehiculo={}, mecanico={})

    @staticmethod
    def to_response_dto(entity: MantenimientoEntity) -> Mantenimiento:
        return Mantenimiento.model_validate(entity)
