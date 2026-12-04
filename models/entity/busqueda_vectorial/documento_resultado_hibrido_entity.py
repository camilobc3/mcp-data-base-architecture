from dataclasses import dataclass


@dataclass
class DocumentoResultadoHibridoEntity:
    _id: int
    doc_id: str
    chunk_id: str
    titulo_seccion: str
    tipo_documento: str
    modalidad: str
    estrategia_chunking: str
    tipo_dano_relacionado: str | None
    vehiculo_id: int | None
    estacion_id: int | None
    contenido_chunk: str
    score_vectorial: float | None
    posicion_vectorial: int | None
    score_textual: float | None
    posicion_textual: int | None
    score_hibrido: float
