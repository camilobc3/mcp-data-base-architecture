from models.dto.common_dto import DTOBase
from models.dto.tipos_dto import BsonInt


class DocumentoResultadoBusquedaDTO(DTOBase):
    documento_id: BsonInt
    doc_id: str
    chunk_id: str
    titulo_seccion: str
    tipo_documento: str
    modalidad: str
    estrategia_chunking: str
    tipo_dano_relacionado: str | None
    vehiculo_id: BsonInt | None
    estacion_id: BsonInt | None
    contenido_chunk: str
    score_similitud: float
