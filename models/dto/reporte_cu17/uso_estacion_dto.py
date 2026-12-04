from models.dto.common_dto import DTOBase
from models.dto.tipos_dto import BsonInt


class UsoEstacionReporteDTO(DTOBase):
    periodo: str
    estacion_id: BsonInt | None
    nombre_estacion: str | None
    cantidad_usos: BsonInt
    monto_descontado_total: float
