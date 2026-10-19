from models.dto.turno_dto import Turno, TurnoCreate
from models.entity.turno_entity import TurnoEntity


class TurnoMapper:
    @staticmethod
    def to_entity(dto: TurnoCreate) -> TurnoEntity:
        data = dto.model_dump(by_alias=True)
        return TurnoEntity(
            **data,
            conductor={},
            vehiculo={},
            ruta={},
        )

    @staticmethod
    def to_response_dto(entity: TurnoEntity) -> Turno:
        data = {
            "_id": entity._id,
            "conductor_id": entity.conductor_id,
            "ruta_id": entity.ruta_id,
            "vehiculo_id": entity.vehiculo_id,
            "fechahorainicio": entity.fechahorainicio,
            "fechahorafin": entity.fechahorafin,
            "tipo": entity.tipo,
        }
        if entity.conductor:
            data["conductor"] = entity.conductor
        if (
            entity.vehiculo
            and "vehiculo_id" in entity.vehiculo
            and "placa_o_identificador" in entity.vehiculo
            and "tipo_vehiculo" in entity.vehiculo
        ):
            data["vehiculo"] = entity.vehiculo
        if (
            entity.ruta
            and "ruta_id" in entity.ruta
            and "nombre_ruta" in entity.ruta
        ):
            data["ruta"] = entity.ruta
        return Turno.model_validate(data)
