from dataclasses import dataclass


@dataclass
class TurnoRutaVehiculoReporteEntity:
    periodo: str
    ruta_id: int | None
    nombre_ruta: str | None
    vehiculo_id: int | None
    placa_o_identificador: str | None
    tipo_vehiculo: str | None
    cantidad_turnos: int
