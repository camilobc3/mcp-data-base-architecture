from datetime import date, datetime
from typing import Literal

from data.reporte_cu17_repository import ReporteCU17Repository
from models.dto.reporte_cu17.reporte_cu17_dto import ReporteCU17DTO
from models.mappers.reporte_cu17.recarga_estacion_reporte_mapper import (
    RecargaEstacionReporteMapper,
)
from models.mappers.reporte_cu17.turno_ruta_vehiculo_reporte_mapper import (
    TurnoRutaVehiculoReporteMapper,
)
from models.mappers.reporte_cu17.uso_estacion_reporte_mapper import (
    UsoEstacionReporteMapper,
)


class ReporteCU17Service:
    def __init__(self, repository: ReporteCU17Repository | None = None) -> None:
        self.repository = repository or ReporteCU17Repository()

    def generar_reporte(
        self,
        desde: date,
        hasta: date,
        granularidad: Literal["diario", "mensual"] = "diario",
        limit: int = 100,
    ) -> ReporteCU17DTO:
        if (
            not isinstance(desde, date)
            or isinstance(desde, datetime)
            or not isinstance(hasta, date)
            or isinstance(hasta, datetime)
        ):
            raise ValueError("desde y hasta deben ser fechas sin hora")
        if hasta < desde:
            raise ValueError("hasta debe ser igual o posterior a desde")
        if granularidad not in {"diario", "mensual"}:
            raise ValueError("granularidad debe ser 'diario' o 'mensual'")
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 1000:
            raise ValueError("limit debe ser un entero entre 1 y 1000")

        updated_at = self.repository.obtener_actualizacion()
        if updated_at is None:
            raise ValueError(
                "El resumen CU-17 aún no está generado. Ejecute "
                "scripts.reportes.refrescar_resumen_cu17 --apply."
            )

        usos, recargas, turnos = self.repository.leer_reporte(
            desde,
            hasta,
            granularidad,
            limit,
        )
        return ReporteCU17DTO(
            desde=desde,
            hasta=hasta,
            granularidad=granularidad,
            actualizado_en=updated_at,
            usos_por_estacion=UsoEstacionReporteMapper.toResponseDTOList(usos),
            recargas_por_estacion=RecargaEstacionReporteMapper.toResponseDTOList(recargas),
            turnos_por_ruta_vehiculo=TurnoRutaVehiculoReporteMapper.toResponseDTOList(turnos),
        )
