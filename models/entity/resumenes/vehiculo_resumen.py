from dataclasses import dataclass


@dataclass
class VehiculoResumen:
    vehiculo_id: int
    placa_o_identificador: str
    tipo_vehiculo: str
