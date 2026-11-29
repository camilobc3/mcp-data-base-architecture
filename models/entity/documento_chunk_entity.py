from dataclasses import dataclass


@dataclass
class DocumentoChunkEntity:
    _id: int
    chunk_id: str
    doc_id: str
    orden_chunk: int
    titulo_seccion: str
    tipo_documento: str
    modalidad: str
    estrategia_chunking: str
    modelo_embedding: str
    tipo_dano_relacionado: str | None
    vehiculo_id: int | None
    estacion_id: int | None
    contenido_chunk: str
    embedding: list[float]
