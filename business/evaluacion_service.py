from datetime import datetime, timezone

from business._service_utils import contador_para
from business.contador_service import ContadorService
from data.entity_document import to_document
from data.evaluacion_repository import EvaluacionRepository
from models.entity.evaluacion_entity import EvaluacionEntity
from models.entity.embebidos.consulta_chunk_ref import ConsultaChunkRef
from models.entity.embebidos.consulta_resultado_texto import ConsultaResultadoTexto
from models.dto.busqueda_vectorial.documento_resultado_dto import (
    DocumentoResultadoBusquedaDTO,
)
from models.dto.busqueda_vectorial.documento_resultado_hibrido_dto import (
    DocumentoResultadoHibridoDTO,
)


class EvaluacionService:
    def __init__(
        self,
        repository: EvaluacionRepository | None = None,
        contador_service: ContadorService | None = None,
    ) -> None:
        self.repository = repository or EvaluacionRepository()
        self.contador_service = contador_service or contador_para(self.repository)

    def obtener_id_ejecucion_existente(
        self,
        *,
        consulta_id: int,
        estrategia_chunking: str | None,
        run_id: str,
        tipo_busqueda: str = "RAG_HIBRIDA",
    ) -> int | None:
        existing = self.repository.findByRun(
            consulta_id=consulta_id,
            estrategia_chunking=estrategia_chunking,
            run_id=run_id,
            tipo_busqueda=tipo_busqueda,
        )
        return None if existing is None else existing["_id"]

    def registrar_ejecucion(
        self,
        *,
        consulta_id: int,
        estrategia_chunking: str | None,
        run_id: str,
        resultados: list[
            DocumentoResultadoBusquedaDTO | DocumentoResultadoHibridoDTO
        ],
        respuesta_generada: str | None,
        evidencia_suficiente: bool | None,
        modelo_respuesta: str | None,
        tipo_busqueda: str = "RAG_HIBRIDA",
    ) -> int:
        resultados_embebidos = []
        for ranking, resultado in enumerate(resultados, start=1):
            is_hybrid = isinstance(resultado, DocumentoResultadoHibridoDTO)
            resultados_embebidos.append(
                ConsultaResultadoTexto(
                    tipo_resultado="TEXTO",
                    ranking=ranking,
                    score_similitud=(
                        resultado.score_hibrido
                        if is_hybrid
                        else resultado.score_similitud
                    ),
                    chunk_ref=ConsultaChunkRef(
                        documento_id=resultado.documento_id,
                        doc_id=resultado.doc_id,
                        chunk_id=resultado.chunk_id,
                    ),
                    contenido_chunk=resultado.contenido_chunk,
                    score_vectorial=resultado.score_vectorial if is_hybrid else None,
                    posicion_vectorial=(
                        resultado.posicion_vectorial if is_hybrid else None
                    ),
                    score_textual=resultado.score_textual if is_hybrid else None,
                    posicion_textual=(
                        resultado.posicion_textual if is_hybrid else None
                    ),
                    score_hibrido=resultado.score_hibrido if is_hybrid else None,
                )
            )
        existing = self.repository.findByRun(
            consulta_id=consulta_id,
            estrategia_chunking=estrategia_chunking,
            run_id=run_id,
            tipo_busqueda=tipo_busqueda,
        )
        evaluacion_id = (
            existing["_id"]
            if existing is not None
            else self.contador_service.obtenerSiguienteId(self.repository.collection.name)
        )
        evaluacion = EvaluacionEntity(
            _id=evaluacion_id,
            consulta_id=consulta_id,
            estrategia_chunking=estrategia_chunking,
            fecha=datetime.now(timezone.utc),
            tipo_busqueda=tipo_busqueda,
            run_id=run_id,
            resultados=resultados_embebidos,
            respuesta_generada=respuesta_generada,
            evidencia_suficiente=evidencia_suficiente,
            modelo_respuesta=modelo_respuesta,
        )
        if existing is None:
            self.repository.create(to_document(evaluacion))
        else:
            self.repository.save(to_document(evaluacion))
        return evaluacion_id
