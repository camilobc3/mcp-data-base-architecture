from dataclasses import dataclass


@dataclass
class RecargaEstacionReporteEntity:
    periodo: str
    estacion_id: int | None
    nombre_estacion: str | None
    cantidad_recargas: int
    monto_recargado_total: float
