from datetime import datetime

from pydantic import Field

from models.dto.common_dto import DTOBase
from models.dto.documento_metadata.documento_metadata_salida_dto import DocumentoMetadataSalidaDTO


class DocumentoSalidaDTO(DTOBase):
    id: int = Field(alias="_id")
    doc_id: int
    chunk_id: int
    codigo_doc: str
    estrategia_chunking: str
    titulo: str
    contenido_texto: str
    texto_chunk: str
    embedding: list[float]
    modelo_embedding: str
    n_chars: int
    n_tokens_aprox: int
    idioma: str
    fuente: str
    fecha: datetime
    metadata: DocumentoMetadataSalidaDTO
