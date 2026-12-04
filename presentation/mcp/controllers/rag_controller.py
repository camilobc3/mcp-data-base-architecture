from typing import Annotated

from pydantic import Field

from models.dto.rag.respuesta_rag_dto import RespuestaRAGDTO

from ..errors import manejar_errores_mcp
from ..orchestrator import mcp, multimodal_rag_service

RAGDocumentLimit = Annotated[int, Field(strict=True, ge=1, le=10)]
RAGImageLimit = Annotated[int, Field(strict=True, ge=0, le=3)]
RAGQuestion = Annotated[
    str,
    Field(strict=True, min_length=1, max_length=4000, pattern=r"\S"),
]


@mcp.tool(annotations={"readOnlyHint": True, "destructiveHint": False})
@manejar_errores_mcp
def responder_pregunta_rag(
    pregunta: RAGQuestion,
    limit_documentos: RAGDocumentLimit = 5,
    limit_imagenes: RAGImageLimit = 3,
    estrategia_chunking: str | None = None,
) -> RespuestaRAGDTO:
    """Responde usando fragmentos documentales e imágenes recuperadas como evidencia."""
    return multimodal_rag_service.responder(
        pregunta,
        limit_documentos=limit_documentos,
        limit_imagenes=limit_imagenes,
        estrategia_chunking=estrategia_chunking,
    )
