from typing import Literal

from models.dto.common_dto import DTOBase
from models.dto.consulta_chunk_ref.consulta_chunk_ref_entrada_dto import ConsultaChunkRefEntradaDTO


class ConsultaResultadoTextoEntradaDTO(DTOBase):
    tipo_resultado: Literal["TEXTO"]
    ranking: int
    score_similitud: float
    chunk_ref: ConsultaChunkRefEntradaDTO
    contenido_chunk: str
    score_vectorial: float | None = None
    posicion_vectorial: int | None = None
    score_textual: float | None = None
    posicion_textual: int | None = None
    score_hibrido: float | None = None
