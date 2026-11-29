from dataclasses import dataclass


@dataclass
class ImagenMetadata:
    modalidad: str
    tipo_dano: str
    vehiculo_id: int | None
    mantenimiento_id: int | None
    estacion_id: int | None
