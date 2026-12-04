from models.dto.common_dto import DTOBase
from models.dto.rag.resultado_estrategia_rag_dto import ResultadoEstrategiaRAGDTO


class ComparacionEstrategiasRAGDTO(DTOBase):
    pregunta: str
    limit_documentos: int
    modalidad: str | None
    tipo_documento: str | None
    sentence_aware: ResultadoEstrategiaRAGDTO
    semantic: ResultadoEstrategiaRAGDTO
