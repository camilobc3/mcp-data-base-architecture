from datetime import datetime

from pydantic import Field

from models.dto.common_dto import DTOBase
from models.dto.imagen_metadata.imagen_metadata_salida_dto import ImagenMetadataSalidaDTO


class ImagenSalidaDTO(DTOBase):
    id: int = Field(alias="_id")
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
    metadata: ImagenMetadataSalidaDTO
