from dataclasses import dataclass
from datetime import datetime

from models.entity.embebidos.documento_metadata import DocumentoMetadata


@dataclass
class DocumentoEntity:
    _id: int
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
    metadata: DocumentoMetadata
