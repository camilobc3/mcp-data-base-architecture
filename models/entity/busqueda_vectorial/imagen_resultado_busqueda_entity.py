from dataclasses import dataclass

from models.entity.embebidos.imagen_metadata import ImagenMetadata


@dataclass
class ImagenResultadoBusquedaEntity:
    _id: int
    codigo_imagen: str
    titulo: str
    descripcion: str
    url_storage: str
    mime_type: str
    etiquetas: list[str]
    metadata: ImagenMetadata
    score: float
