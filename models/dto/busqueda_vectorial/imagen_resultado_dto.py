from models.dto.common_dto import DTOBase
from models.dto.imagen_metadata.imagen_metadata_salida_dto import ImagenMetadataSalidaDTO
from models.dto.tipos_dto import BsonInt


class ImagenResultadoBusquedaDTO(DTOBase):
    imagen_id: BsonInt
    codigo_imagen: str
    titulo: str
    descripcion: str
    url_storage: str
    mime_type: str
    etiquetas: list[str]
    metadata: ImagenMetadataSalidaDTO
    score_similitud: float
