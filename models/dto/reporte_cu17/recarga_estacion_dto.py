from models.dto.common_dto import DTOBase
from models.dto.tipos_dto import BsonInt


class RecargaEstacionReporteDTO(DTOBase):
    periodo: str
    estacion_id: BsonInt | None
    nombre_estacion: str | None
    cantidad_recargas: BsonInt
    monto_recargado_total: float
