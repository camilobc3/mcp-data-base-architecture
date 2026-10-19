from dataclasses import dataclass
from datetime import datetime

from models.entity.embebidos.imagen_metadata import ImagenMetadata


@dataclass
class ImagenEntity:
    _id: int
    codigo_imagen: str
    titulo: str
    descripcion: str
    url_storage: str
    mime_type: str
    etiquetas: list[str]
    embedding_imagen: list[float]
    embedding_texto: list[float]
    modelo_embedding: str
    fecha_ingesta: datetime
    metadata: ImagenMetadata
