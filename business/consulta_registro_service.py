from collections.abc import Sequence
from datetime import datetime, timezone
from typing import Any

from business._service_utils import contador_para
from business.contador_service import ContadorService
from data.consulta_repository import ConsultaRepository
from data.entity_document import to_document
from models.entity.consulta_entity import ConsultaEntity
from models.entity.embebidos.consulta_caso_prueba import ConsultaCasoPrueba
from models.entity.embebidos.consulta_chunk_ref import ConsultaChunkRef
from models.entity.embebidos.consulta_ejecucion import ConsultaEjecucion
from models.entity.embebidos.consulta_filtros import ConsultaFiltros
from models.entity.embebidos.consulta_imagen_ref import ConsultaImagenRef
from models.entity.embebidos.consulta_resultado_imagen import ConsultaResultadoImagen
from models.entity.embebidos.consulta_resultado_texto import ConsultaResultadoTexto
from models.dto.busqueda_vectorial.documento_resultado_dto import DocumentoResultadoBusquedaDTO
from models.dto.busqueda_vectorial.documento_resultado_hibrido_dto import (
    DocumentoResultadoHibridoDTO,
)
from models.dto.busqueda_vectorial.imagen_resultado_dto import ImagenResultadoBusquedaDTO


class ConsultaRegistroService:
    def __init__(
        self,
        repository: ConsultaRepository | None = None,
        contador_service: ContadorService | None = None,
    ) -> None:
        self.repository = repository or ConsultaRepository()
        self.contador_service = contador_service or contador_para(self.repository)

    def registrar(
        self,
        *,
        tipo_consulta: str,
        herramienta: str,
        texto_pregunta: str | None,
        parametros: dict[str, Any],
        consulta_generada: str | None = None,
        total_resultados: int | None = None,
        duracion_ms: int | None = None,
        estado: str = "COMPLETADA",
        imagen_origen: str | None = None,
        filtros: ConsultaFiltros | None = None,
        caso_prueba: ConsultaCasoPrueba | None = None,
        ejecuciones: list[ConsultaEjecucion] | None = None,
    ) -> int:
        consulta_id = self.contador_service.obtenerSiguienteId(self.repository.collection.name)
        consulta = ConsultaEntity(
            _id=consulta_id,
            tipo_consulta=tipo_consulta,
            texto_pregunta=texto_pregunta,
            imagen_origen=imagen_origen,
            fecha=datetime.now(timezone.utc),
            filtros=filtros or ConsultaFiltros(),
            caso_prueba=caso_prueba,
            ejecuciones=ejecuciones or [],
            origen="MCP",
            herramienta=herramienta,
            parametros=parametros,
            consulta_generada=consulta_generada,
            total_resultados=total_resultados,
            duracion_ms=duracion_ms,
            estado=estado,
        )
        self.repository.create(to_document(consulta))
        return consulta_id

    def registrar_caso_benchmark(
        self,
        *,
        codigo: str,
        pregunta: str,
        caso_uso: str,
        involucra: list[str],
        criterio_evaluacion: str,
        modalidad: str | None,
        tipo_documento: str,
        comportamiento_esperado: str | None = None,
    ) -> int:
        caso_prueba = ConsultaCasoPrueba(
            codigo=codigo,
            caso_uso=caso_uso,
            involucra=involucra,
            criterio_evaluacion=criterio_evaluacion,
            comportamiento_esperado=comportamiento_esperado,
        )
        filtros = ConsultaFiltros(modalidad=modalidad, tipo_documento=tipo_documento)
        existing = self.repository.findByCaseCode(codigo)
        if existing is not None:
            expected_case = to_document(caso_prueba)
            expected_filters = to_document(filtros)
            if (
                existing.get("texto_pregunta") != pregunta
                or existing.get("caso_prueba") != expected_case
                or existing.get("filtros") != expected_filters
            ):
                raise ValueError(
                    f"El caso {codigo} ya existe con datos diferentes; no se modificó."
                )
            return existing["_id"]

        return self.registrar(
            tipo_consulta="BENCHMARK_VECTORIAL",
            herramienta="benchmark_cp",
            texto_pregunta=pregunta,
            parametros={"codigo_caso": codigo},
            estado="PENDIENTE_EVALUACION",
            filtros=filtros,
            caso_prueba=caso_prueba,
        )

    def registrar_busqueda_documental(
        self,
        *,
        tipo_consulta: str,
        herramienta: str,
        pregunta: str,
        parametros: dict[str, Any],
        estrategia_chunking: str | None,
        resultados: Sequence[DocumentoResultadoBusquedaDTO | DocumentoResultadoHibridoDTO],
        resultados_imagenes: Sequence[ImagenResultadoBusquedaDTO] = (),
        respuesta_generada: str = "",
        duracion_ms: int | None = None,
        caso_prueba: ConsultaCasoPrueba | None = None,
    ) -> int:
        textos: list[ConsultaResultadoTexto] = []
        for ranking, resultado in enumerate(resultados, start=1):
            es_hibrido = isinstance(resultado, DocumentoResultadoHibridoDTO)
            textos.append(
                ConsultaResultadoTexto(
                    tipo_resultado="TEXTO",
                    ranking=ranking,
                    score_similitud=(
                        resultado.score_hibrido if es_hibrido else resultado.score_similitud
                    ),
                    chunk_ref=ConsultaChunkRef(
                        documento_id=resultado.documento_id,
                        doc_id=resultado.doc_id,
                        chunk_id=resultado.chunk_id,
                    ),
                    contenido_chunk=resultado.contenido_chunk,
                    score_vectorial=resultado.score_vectorial if es_hibrido else None,
                    posicion_vectorial=resultado.posicion_vectorial if es_hibrido else None,
                    score_textual=resultado.score_textual if es_hibrido else None,
                    posicion_textual=resultado.posicion_textual if es_hibrido else None,
                    score_hibrido=resultado.score_hibrido if es_hibrido else None,
                )
            )

        imagenes = [
            ConsultaResultadoImagen(
                tipo_resultado="IMAGEN",
                ranking=ranking,
                score_similitud=resultado.score_similitud,
                imagen_ref=ConsultaImagenRef(
                    imagen_id=resultado.imagen_id,
                    codigo_imagen=resultado.codigo_imagen,
                ),
                descripcion=resultado.descripcion,
            )
            for ranking, resultado in enumerate(resultados_imagenes, start=1)
        ]
        ejecucion = ConsultaEjecucion(
            estrategia_chunking=estrategia_chunking or "sin_filtro",
            top_k_text=len(textos),
            top_k_images=len(imagenes),
            respuesta_generada=respuesta_generada,
            resultados=[*textos, *imagenes],
        )
        return self.registrar(
            tipo_consulta=tipo_consulta,
            herramienta=herramienta,
            texto_pregunta=pregunta,
            parametros=parametros,
            total_resultados=len(textos) + len(imagenes),
            duracion_ms=duracion_ms,
            caso_prueba=caso_prueba,
            ejecuciones=[ejecucion],
        )

    def registrar_busqueda_imagenes(
        self,
        *,
        tipo_consulta: str,
        herramienta: str,
        texto_pregunta: str | None,
        imagen_origen: str | None,
        parametros: dict[str, Any],
        resultados: list[ImagenResultadoBusquedaDTO],
        duracion_ms: int | None = None,
    ) -> int:
        imagenes = [
            ConsultaResultadoImagen(
                tipo_resultado="IMAGEN",
                ranking=ranking,
                score_similitud=resultado.score_similitud,
                imagen_ref=ConsultaImagenRef(
                    imagen_id=resultado.imagen_id,
                    codigo_imagen=resultado.codigo_imagen,
                ),
                descripcion=resultado.descripcion,
            )
            for ranking, resultado in enumerate(resultados, start=1)
        ]
        ejecucion = ConsultaEjecucion(
            estrategia_chunking="no_aplica",
            top_k_text=0,
            top_k_images=len(imagenes),
            respuesta_generada="",
            resultados=imagenes,
        )
        return self.registrar(
            tipo_consulta=tipo_consulta,
            herramienta=herramienta,
            texto_pregunta=texto_pregunta,
            imagen_origen=imagen_origen,
            parametros=parametros,
            total_resultados=len(imagenes),
            duracion_ms=duracion_ms,
            ejecuciones=[ejecucion],
        )
