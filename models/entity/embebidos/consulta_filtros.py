from dataclasses import dataclass


@dataclass
class ConsultaFiltros:
    tipo_vehiculo: str | None = None
    modalidad: str | None = None
    tipo_documento: str | None = None
