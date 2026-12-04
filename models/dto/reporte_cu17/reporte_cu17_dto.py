from datetime import date, datetime
from typing import Literal

from models.dto.common_dto import DTOBase
from models.dto.reporte_cu17.recarga_estacion_dto import RecargaEstacionReporteDTO
from models.dto.reporte_cu17.turno_ruta_vehiculo_dto import TurnoRutaVehiculoReporteDTO
from models.dto.reporte_cu17.uso_estacion_dto import UsoEstacionReporteDTO


class ReporteCU17DTO(DTOBase):
    desde: date
    hasta: date
    granularidad: Literal["diario", "mensual"]
    actualizado_en: datetime
    usos_por_estacion: list[UsoEstacionReporteDTO]
    recargas_por_estacion: list[RecargaEstacionReporteDTO]
    turnos_por_ruta_vehiculo: list[TurnoRutaVehiculoReporteDTO]
