from models.dto.common_dto import DTOBase


class VehiculoResumenDTO(DTOBase):
    vehiculo_id: int
    placa_o_identificador: str
    tipo_vehiculo: str
