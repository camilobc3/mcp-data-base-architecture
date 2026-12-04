from models.dto.common_dto import DTOBase
from models.dto.tipos_dto import BsonInt


class DocumentoResultadoHibridoDTO(DTOBase):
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
    score_vectorial: float | None
    posicion_vectorial: BsonInt | None
    score_textual: float | None
    posicion_textual: BsonInt | None
    score_hibrido: float
