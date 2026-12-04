from typing import Annotated
from time import perf_counter

from pydantic import Field

from models.dto.rag.comparacion_estrategias_rag_dto import (
    ComparacionEstrategiasRAGDTO,
)
from models.dto.rag.resultado_estrategia_rag_dto import ResultadoEstrategiaRAGDTO
from models.dto.rag.respuesta_rag_dto import RespuestaRAGDTO

from ..errors import manejar_errores_mcp
from ..orchestrator import consulta_registro_service, mcp, multimodal_rag_service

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
    modalidad: str | None = None,
    tipo_documento: str | None = None,
) -> RespuestaRAGDTO:
    """Responde usando fragmentos documentales e imágenes recuperadas como evidencia."""
    inicio = perf_counter()
    parametros = {
        "limit_documentos": limit_documentos,
        "limit_imagenes": limit_imagenes,
        "estrategia_chunking": estrategia_chunking,
        "modalidad": modalidad,
        "tipo_documento": tipo_documento,
    }
    try:
        ejecucion = multimodal_rag_service.responder_con_evidencia(
            pregunta,
            limit_documentos=limit_documentos,
            limit_imagenes=limit_imagenes,
            estrategia_chunking=estrategia_chunking,
            modalidad=modalidad,
            tipo_documento=tipo_documento,
        )
    except Exception:
        consulta_registro_service.registrar(
            tipo_consulta="RAG",
            herramienta="responder_pregunta_rag",
            texto_pregunta=pregunta,
            parametros=parametros,
            duracion_ms=round((perf_counter() - inicio) * 1000),
            estado="FALLIDA",
        )
        raise

    consulta_registro_service.registrar_busqueda_documental(
        tipo_consulta="RAG",
        herramienta="responder_pregunta_rag",
        pregunta=pregunta,
        parametros=parametros,
        estrategia_chunking=estrategia_chunking,
        resultados=ejecucion.documentos_recuperados,
        resultados_imagenes=ejecucion.imagenes_recuperadas,
        respuesta_generada=ejecucion.respuesta.respuesta,
        duracion_ms=round((perf_counter() - inicio) * 1000),
    )
    return ejecucion.respuesta


@mcp.tool(annotations={"readOnlyHint": True, "destructiveHint": False})
@manejar_errores_mcp
def comparar_estrategias_rag(
    pregunta: RAGQuestion,
    limit_documentos: RAGDocumentLimit = 5,
    modalidad: str | None = None,
    tipo_documento: str | None = None,
) -> ComparacionEstrategiasRAGDTO:
    """Compara respuestas y chunks RAG con sentence_aware y semantic."""
    comparaciones = {}
    for estrategia in ("sentence_aware", "semantic"):
        inicio = perf_counter()
        parametros = {
            "limit_documentos": limit_documentos,
            "limit_imagenes": 0,
            "estrategia_chunking": estrategia,
            "modalidad": modalidad,
            "tipo_documento": tipo_documento,
        }
        try:
            ejecucion = multimodal_rag_service.responder_con_evidencia(
                pregunta,
                limit_documentos=limit_documentos,
                limit_imagenes=0,
                estrategia_chunking=estrategia,
                modalidad=modalidad,
                tipo_documento=tipo_documento,
            )
        except Exception:
            consulta_registro_service.registrar(
                tipo_consulta="RAG_COMPARACION",
                herramienta="comparar_estrategias_rag",
                texto_pregunta=pregunta,
                parametros=parametros,
                duracion_ms=round((perf_counter() - inicio) * 1000),
                estado="FALLIDA",
            )
            raise

        consulta_registro_service.registrar_busqueda_documental(
            tipo_consulta="RAG_COMPARACION",
            herramienta="comparar_estrategias_rag",
            pregunta=pregunta,
            parametros=parametros,
            estrategia_chunking=estrategia,
            resultados=ejecucion.documentos_recuperados,
            respuesta_generada=ejecucion.respuesta.respuesta,
            duracion_ms=round((perf_counter() - inicio) * 1000),
        )
        comparaciones[estrategia] = ResultadoEstrategiaRAGDTO(
            estrategia_chunking=estrategia,
            respuesta=ejecucion.respuesta,
            documentos_recuperados=ejecucion.documentos_recuperados,
        )

    return ComparacionEstrategiasRAGDTO(
        pregunta=pregunta,
        limit_documentos=limit_documentos,
        modalidad=modalidad,
        tipo_documento=tipo_documento,
        sentence_aware=comparaciones["sentence_aware"],
        semantic=comparaciones["semantic"],
    )
