from dataclasses import dataclass


@dataclass
class ImagenMetadata:
    estacion_id: int | None
    mantenimiento_id: int | None
    resolucion: str
    tamanio_kb: int
