from typing import Literal

from models.dto.common_dto import DTOBase
from models.dto.busqueda_vectorial.documento_resultado_hibrido_dto import (
    DocumentoResultadoHibridoDTO,
)
from models.dto.rag.respuesta_rag_dto import RespuestaRAGDTO


class ResultadoEstrategiaRAGDTO(DTOBase):
    estrategia_chunking: Literal["sentence_aware", "semantic"]
    respuesta: RespuestaRAGDTO
    documentos_recuperados: list[DocumentoResultadoHibridoDTO]
