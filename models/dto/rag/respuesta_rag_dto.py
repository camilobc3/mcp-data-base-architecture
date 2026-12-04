from models.dto.common_dto import DTOBase
from models.dto.rag.fuente_rag_dto import FuenteRAGDTO


class RespuestaRAGDTO(DTOBase):
    respuesta: str
    evidencia_suficiente: bool
    fuentes: list[FuenteRAGDTO]
