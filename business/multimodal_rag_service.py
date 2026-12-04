from __future__ import annotations

from dataclasses import dataclass

from business.rag_contracts import (
    GeneratedRAGAnswer,
    MultimodalRAGGenerator,
    RAGEvidence,
)
from business.vector_search_service import VectorSearchService
from models.dto.busqueda_vectorial.documento_resultado_dto import (
    DocumentoResultadoBusquedaDTO,
)
from models.dto.busqueda_vectorial.documento_resultado_hibrido_dto import (
    DocumentoResultadoHibridoDTO,
)
from models.dto.busqueda_vectorial.imagen_resultado_dto import (
    ImagenResultadoBusquedaDTO,
)
from models.dto.rag.fuente_rag_dto import FuenteRAGDTO
from models.dto.rag.respuesta_rag_dto import RespuestaRAGDTO


@dataclass(frozen=True)
class RAGExecutionResult:
    respuesta: RespuestaRAGDTO
    documentos_recuperados: list[
        DocumentoResultadoBusquedaDTO | DocumentoResultadoHibridoDTO
    ]
    imagenes_recuperadas: list[ImagenResultadoBusquedaDTO]


class MultimodalRAGService:
    MAX_QUESTION_CHARS = 4000

    def __init__(
        self,
        vector_search_service: VectorSearchService | None = None,
        generator: MultimodalRAGGenerator | None = None,
    ) -> None:
        if generator is None:
            from data.groq_rag_client import GroqRAGClient

            generator = GroqRAGClient()
        self.vector_search_service = vector_search_service or VectorSearchService()
        self.generator = generator

    def responder(
        self,
        pregunta: str,
        *,
        limit_documentos: int = 5,
        limit_imagenes: int = 3,
        estrategia_chunking: str | None = None,
        modalidad: str | None = None,
        tipo_documento: str | None = None,
    ) -> RespuestaRAGDTO:
        return self.responder_con_evidencia(
            pregunta,
            limit_documentos=limit_documentos,
            limit_imagenes=limit_imagenes,
            estrategia_chunking=estrategia_chunking,
            modalidad=modalidad,
            tipo_documento=tipo_documento,
        ).respuesta

    def responder_con_evidencia(
        self,
        pregunta: str,
        *,
        limit_documentos: int = 5,
        limit_imagenes: int = 3,
        estrategia_chunking: str | None = None,
        modalidad: str | None = None,
        tipo_documento: str | None = None,
    ) -> RAGExecutionResult:
        question = self._validate_question(pregunta)
        self._validate_limit(limit_documentos, "limit_documentos", 1, 10)
        self._validate_limit(limit_imagenes, "limit_imagenes", 0, 3)

        document_filters = {
            key: value
            for key, value in {
                "estrategia_chunking": estrategia_chunking,
                "modalidad": modalidad,
                "tipo_documento": tipo_documento,
            }.items()
            if value is not None
        }
        documents = self.vector_search_service.buscar_documentos_hibrida(
            question,
            limit=limit_documentos,
            **document_filters,
        )
        images = (
            self.vector_search_service.buscar_imagenes_por_texto(
                question,
                limit=limit_imagenes,
            )
            if limit_imagenes
            else []
        )

        evidence = self._build_evidence(documents, images)
        if not evidence:
            return RAGExecutionResult(
                respuesta=RespuestaRAGDTO(
                    respuesta="No encontré evidencia documental ni visual suficiente para responder.",
                    evidencia_suficiente=False,
                    fuentes=[],
                ),
                documentos_recuperados=documents,
                imagenes_recuperadas=images,
            )

        generated = self.generator.generate(question, evidence)
        valid_references = {item.reference for item in evidence}
        if not isinstance(generated, GeneratedRAGAnswer):
            raise TypeError("El generador RAG devolvió un resultado incompatible.")
        if not isinstance(generated.answer, str) or not generated.answer.strip():
            raise ValueError("El generador RAG devolvió una respuesta vacía.")
        if len(set(generated.citations)) != len(generated.citations):
            raise ValueError("La respuesta RAG contiene referencias duplicadas.")
        if not set(generated.citations).issubset(valid_references):
            raise ValueError("La respuesta RAG cita una fuente recuperada inexistente.")
        if generated.sufficient_evidence and not generated.citations:
            raise ValueError("La respuesta RAG no citó evidencia suficiente.")
        if not generated.sufficient_evidence and not generated.citations:
            return RAGExecutionResult(
                respuesta=RespuestaRAGDTO(
                    respuesta="La evidencia recuperada no es suficiente para responder.",
                    evidencia_suficiente=False,
                    fuentes=[],
                ),
                documentos_recuperados=documents,
                imagenes_recuperadas=images,
            )

        evidence_by_reference = {item.reference: item for item in evidence}
        sources = [
            self._to_source(evidence_by_reference[reference])
            for reference in generated.citations
        ]
        return RAGExecutionResult(
            respuesta=RespuestaRAGDTO(
                respuesta=generated.answer.strip(),
                evidencia_suficiente=generated.sufficient_evidence,
                fuentes=sources,
            ),
            documentos_recuperados=documents,
            imagenes_recuperadas=images,
        )

    @staticmethod
    def _validate_question(question: str) -> str:
        if not isinstance(question, str) or not question.strip():
            raise ValueError("La pregunta debe ser un texto no vacío.")
        normalized = question.strip()
        if len(normalized) > MultimodalRAGService.MAX_QUESTION_CHARS:
            raise ValueError(
                f"La pregunta no puede superar {MultimodalRAGService.MAX_QUESTION_CHARS} caracteres."
            )
        return normalized

    @staticmethod
    def _validate_limit(value: int, name: str, minimum: int, maximum: int) -> None:
        if isinstance(value, bool) or not isinstance(value, int) or not minimum <= value <= maximum:
            raise ValueError(f"{name} debe ser un entero entre {minimum} y {maximum}.")

    @staticmethod
    def _build_evidence(
        documents: list[
            DocumentoResultadoBusquedaDTO | DocumentoResultadoHibridoDTO
        ],
        images: list[ImagenResultadoBusquedaDTO],
    ) -> list[RAGEvidence]:
        evidence: list[RAGEvidence] = []
        for index, document in enumerate(documents, start=1):
            is_hybrid = isinstance(document, DocumentoResultadoHibridoDTO)
            metadata = (
                f"Documento: {document.doc_id}; fragmento: {document.chunk_id}; "
                f"tipo: {document.tipo_documento}; modalidad: {document.modalidad}; "
                f"estrategia de chunking: {document.estrategia_chunking}."
            )
            if document.tipo_dano_relacionado:
                metadata += f" Daño relacionado: {document.tipo_dano_relacionado}."
            evidence.append(RAGEvidence(
                reference=f"D{index}",
                kind="document",
                source_id=document.documento_id,
                identifier=f"{document.doc_id}/{document.chunk_id}",
                title=document.titulo_seccion,
                text=f"{metadata}\nContenido: {document.contenido_chunk}",
                score=(
                    document.score_hibrido
                    if is_hybrid
                    else document.score_similitud
                ),
                chunk_id=document.chunk_id,
            ))

        for index, image in enumerate(images, start=1):
            metadata = image.metadata
            details = [
                f"Imagen: {image.codigo_imagen}",
                f"Modalidad: {metadata.modalidad}",
                f"Tipo de daño: {metadata.tipo_dano}",
            ]
            if metadata.vehiculo_id is not None:
                details.append(f"Vehículo ID: {metadata.vehiculo_id}")
            if metadata.mantenimiento_id is not None:
                details.append(f"Mantenimiento ID: {metadata.mantenimiento_id}")
            if metadata.estacion_id is not None:
                details.append(f"Estación ID: {metadata.estacion_id}")
            if image.etiquetas:
                details.append(f"Etiquetas: {', '.join(image.etiquetas)}")
            evidence.append(RAGEvidence(
                reference=f"I{index}",
                kind="image",
                source_id=image.imagen_id,
                identifier=image.codigo_imagen,
                title=image.titulo,
                text=f"Descripción: {image.descripcion}\n" + "\n".join(details),
                score=image.score_similitud,
                image_url=image.url_storage,
                mime_type=image.mime_type,
            ))
        return evidence

    @staticmethod
    def _to_source(evidence: RAGEvidence) -> FuenteRAGDTO:
        return FuenteRAGDTO(
            referencia=evidence.reference,
            tipo="documento" if evidence.kind == "document" else "imagen",
            fuente_id=evidence.source_id,
            identificador=evidence.identifier,
            titulo=evidence.title,
            extracto=evidence.text,
            score_similitud=evidence.score,
            chunk_id=evidence.chunk_id,
            url_storage=evidence.image_url,
        )
