from dataclasses import dataclass


@dataclass
class DocumentoResultadoBusquedaEntity:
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
    score: float
