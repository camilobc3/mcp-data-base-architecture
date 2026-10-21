from datetime import datetime

from models.dto.common_dto import DTOBase
from models.dto.imagen_metadata.imagen_metadata_entrada_dto import ImagenMetadataEntradaDTO


class ImagenEntradaDTO(DTOBase):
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
    metadata: ImagenMetadataEntradaDTO
