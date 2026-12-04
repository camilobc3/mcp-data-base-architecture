from dataclasses import dataclass


@dataclass
class UsoEstacionReporteEntity:
    periodo: str
    estacion_id: int | None
    nombre_estacion: str | None
    cantidad_usos: int
    monto_descontado_total: float
