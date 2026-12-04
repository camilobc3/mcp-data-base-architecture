from models.dto.common_dto import DTOBase
from models.dto.tipos_dto import BsonInt


class TurnoRutaVehiculoReporteDTO(DTOBase):
    periodo: str
    ruta_id: BsonInt | None
    nombre_ruta: str | None
    vehiculo_id: BsonInt | None
    placa_o_identificador: str | None
    tipo_vehiculo: str | None
    cantidad_turnos: BsonInt
