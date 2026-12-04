from dataclasses import dataclass
from typing import Literal

from models.entity.embebidos.consulta_chunk_ref import ConsultaChunkRef


@dataclass
class ConsultaResultadoTexto:
    tipo_resultado: Literal["TEXTO"]
    ranking: int
    score_similitud: float
    chunk_ref: ConsultaChunkRef
    contenido_chunk: str
    score_vectorial: float | None = None
    posicion_vectorial: int | None = None
    score_textual: float | None = None
    posicion_textual: int | None = None
    score_hibrido: float | None = None
