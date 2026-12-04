from collections.abc import Callable
from time import perf_counter
from typing import Annotated, TypeVar
from uuid import uuid4

from fastmcp.utilities.types import Image
from pydantic import Field

from models.dto.busqueda_vectorial.documento_resultado_dto import DocumentoResultadoBusquedaDTO
from models.dto.busqueda_vectorial.busqueda_documentos_evaluada_dto import (
    BusquedaDocumentosEvaluadaDTO,
)
from models.dto.busqueda_vectorial.documento_resultado_hibrido_dto import (
    DocumentoResultadoHibridoDTO,
)
from models.dto.busqueda_vectorial.imagen_resultado_dto import ImagenResultadoBusquedaDTO
from models.dto.tipos_dto import BsonInt

from ..errors import manejar_errores_mcp
from ..orchestrator import (
    consulta_registro_service,
    evaluacion_service,
    imagen_visual_service,
    mcp,
    vector_search_service,
)

VectorLimit = Annotated[int, Field(strict=True, ge=1, le=100)]
ImageSearchLimit = Annotated[int, Field(strict=True, ge=1, le=3)]
TDocumentoResult = TypeVar(
    "TDocumentoResult",
    DocumentoResultadoBusquedaDTO,
    DocumentoResultadoHibridoDTO,
)


def _registrar_fallo(
    *,
    tipo_consulta: str,
    herramienta: str,
    pregunta: str | None,
    parametros: dict[str, int | str | None],
    inicio: float,
    imagen_origen: str | None = None,
) -> None:
    consulta_registro_service.registrar(
        tipo_consulta=tipo_consulta,
        herramienta=herramienta,
        texto_pregunta=pregunta,
        imagen_origen=imagen_origen,
        parametros=parametros,
        duracion_ms=round((perf_counter() - inicio) * 1000),
        estado="FALLIDA",
    )


def _ejecutar_busqueda_documental(
    *,
    tipo_consulta: str,
    herramienta: str,
    pregunta: str,
    parametros: dict[str, int | str | None],
    estrategia_chunking: str | None,
    accion: Callable[[], list[TDocumentoResult]],
) -> list[TDocumentoResult]:
    inicio = perf_counter()
    try:
        resultados = accion()
    except Exception:
        _registrar_fallo(
            tipo_consulta=tipo_consulta,
            herramienta=herramienta,
            pregunta=pregunta,
            parametros=parametros,
            inicio=inicio,
        )
        raise

    consulta_registro_service.registrar_busqueda_documental(
        tipo_consulta=tipo_consulta,
        herramienta=herramienta,
        pregunta=pregunta,
        parametros=parametros,
        estrategia_chunking=estrategia_chunking,
        resultados=resultados,
        duracion_ms=round((perf_counter() - inicio) * 1000),
    )
    return resultados


def _ejecutar_busqueda_imagenes(
    *,
    tipo_consulta: str,
    herramienta: str,
    texto_pregunta: str | None,
    imagen_origen: str | None,
    parametros: dict[str, int | str | None],
    accion: Callable[[], list[ImagenResultadoBusquedaDTO]],
) -> list[ImagenResultadoBusquedaDTO]:
    inicio = perf_counter()
    try:
        resultados = accion()
    except Exception:
        _registrar_fallo(
            tipo_consulta=tipo_consulta,
            herramienta=herramienta,
            pregunta=texto_pregunta,
            parametros=parametros,
            inicio=inicio,
            imagen_origen=imagen_origen,
        )
        raise

    consulta_registro_service.registrar_busqueda_imagenes(
        tipo_consulta=tipo_consulta,
        herramienta=herramienta,
        texto_pregunta=texto_pregunta,
        imagen_origen=imagen_origen,
        parametros=parametros,
        resultados=resultados,
        duracion_ms=round((perf_counter() - inicio) * 1000),
    )
    return resultados


def _adjuntar_imagenes_a_resultados(
    resultados: list[ImagenResultadoBusquedaDTO],
) -> list[str | Image]:
    imagenes = imagen_visual_service.adjuntar_imagenes(resultados)
    if not imagenes:
        return ["No se encontraron imágenes para la consulta."]

    content: list[str | Image] = []
    for resultado, imagen in imagenes:
        metadata = resultado.metadata
        content.append(
            f"{resultado.codigo_imagen} — {resultado.titulo}\n"
            f"Descripción: {resultado.descripcion}\n"
            f"Score de similitud: {resultado.score_similitud:.4f}\n"
            f"Modalidad: {metadata.modalidad}; tipo de daño: {metadata.tipo_dano}\n"
            f"Etiquetas: {', '.join(resultado.etiquetas)}"
        )
        content.append(Image(data=imagen.data, format=imagen.format))

    return content


@mcp.tool(annotations={"readOnlyHint": True, "destructiveHint": False})
@manejar_errores_mcp
def buscar_documentos(
    query: str,
    limit: VectorLimit = 5,
    estrategia_chunking: str | None = None,
    vehiculo_id: BsonInt | None = None,
    estacion_id: BsonInt | None = None,
    tipo_dano_relacionado: str | None = None,
    tipo_documento: str | None = None,
    modalidad: str | None = None,
) -> list[DocumentoResultadoBusquedaDTO]:
    """Busca chunks por similitud semántica en el índice vectorial de documentos."""
    parametros = {
        "limit": limit,
        "estrategia_chunking": estrategia_chunking,
        "vehiculo_id": vehiculo_id,
        "estacion_id": estacion_id,
        "tipo_dano_relacionado": tipo_dano_relacionado,
        "tipo_documento": tipo_documento,
        "modalidad": modalidad,
    }
    return _ejecutar_busqueda_documental(
        tipo_consulta="VECTORIAL_TEXTO",
        herramienta="buscar_documentos",
        pregunta=query,
        parametros=parametros,
        estrategia_chunking=estrategia_chunking,
        accion=lambda: vector_search_service.buscar_documentos(
            query,
            limit=limit,
            estrategia_chunking=estrategia_chunking,
            vehiculo_id=vehiculo_id,
            estacion_id=estacion_id,
            tipo_dano_relacionado=tipo_dano_relacionado,
            tipo_documento=tipo_documento,
            modalidad=modalidad,
        ),
    )


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": False})
@manejar_errores_mcp
def buscar_documentos_y_evaluar(
    query: str,
    limit: VectorLimit = 5,
    estrategia_chunking: str | None = None,
    vehiculo_id: BsonInt | None = None,
    estacion_id: BsonInt | None = None,
    tipo_dano_relacionado: str | None = None,
    tipo_documento: str | None = None,
    modalidad: str | None = None,
) -> BusquedaDocumentosEvaluadaDTO:
    """Busca chunks por similitud vectorial y guarda la ejecución en evaluaciones."""
    parametros = {
        "limit": limit,
        "estrategia_chunking": estrategia_chunking,
        "vehiculo_id": vehiculo_id,
        "estacion_id": estacion_id,
        "tipo_dano_relacionado": tipo_dano_relacionado,
        "tipo_documento": tipo_documento,
        "modalidad": modalidad,
    }
    inicio = perf_counter()
    try:
        resultados = vector_search_service.buscar_documentos(
            query,
            limit=limit,
            estrategia_chunking=estrategia_chunking,
            vehiculo_id=vehiculo_id,
            estacion_id=estacion_id,
            tipo_dano_relacionado=tipo_dano_relacionado,
            tipo_documento=tipo_documento,
            modalidad=modalidad,
        )
    except Exception:
        _registrar_fallo(
            tipo_consulta="VECTORIAL_TEXTO",
            herramienta="buscar_documentos_y_evaluar",
            pregunta=query,
            parametros=parametros,
            inicio=inicio,
        )
        raise

    duracion_ms = round((perf_counter() - inicio) * 1000)
    consulta_id = consulta_registro_service.registrar_busqueda_documental(
        tipo_consulta="VECTORIAL_TEXTO",
        herramienta="buscar_documentos_y_evaluar",
        pregunta=query,
        parametros=parametros,
        estrategia_chunking=estrategia_chunking,
        resultados=resultados,
        duracion_ms=duracion_ms,
    )
    run_id = uuid4().hex
    evaluacion_id = evaluacion_service.registrar_ejecucion(
        consulta_id=consulta_id,
        estrategia_chunking=estrategia_chunking,
        run_id=run_id,
        resultados=resultados,
        respuesta_generada=None,
        evidencia_suficiente=None,
        modelo_respuesta=None,
        tipo_busqueda="VECTORIAL",
    )
    return BusquedaDocumentosEvaluadaDTO(
        tipo_busqueda="VECTORIAL",
        run_id=run_id,
        consulta_id=consulta_id,
        evaluacion_id=evaluacion_id,
        resultados=resultados,
    )


@mcp.tool(annotations={"readOnlyHint": True, "destructiveHint": False})
@manejar_errores_mcp
def buscar_documentos_hibrida(
    query: str,
    limit: VectorLimit = 5,
    estrategia_chunking: str | None = None,
    vehiculo_id: BsonInt | None = None,
    estacion_id: BsonInt | None = None,
    tipo_dano_relacionado: str | None = None,
    tipo_documento: str | None = None,
    modalidad: str | None = None,
) -> list[DocumentoResultadoHibridoDTO]:
    """Combina resultados de búsqueda léxica y vectorial con fusión RRF."""
    parametros = {
        "limit": limit,
        "estrategia_chunking": estrategia_chunking,
        "vehiculo_id": vehiculo_id,
        "estacion_id": estacion_id,
        "tipo_dano_relacionado": tipo_dano_relacionado,
        "tipo_documento": tipo_documento,
        "modalidad": modalidad,
    }
    resultados = _ejecutar_busqueda_documental(
        tipo_consulta="HIBRIDA",
        herramienta="buscar_documentos_hibrida",
        pregunta=query,
        parametros=parametros,
        estrategia_chunking=estrategia_chunking,
        accion=lambda: vector_search_service.buscar_documentos_hibrida(
            query,
            limit=limit,
            estrategia_chunking=estrategia_chunking,
            vehiculo_id=vehiculo_id,
            estacion_id=estacion_id,
            tipo_dano_relacionado=tipo_dano_relacionado,
            tipo_documento=tipo_documento,
            modalidad=modalidad,
        ),
    )
    return resultados


@mcp.tool(annotations={"readOnlyHint": True, "destructiveHint": False})
@manejar_errores_mcp
def buscar_imagenes_por_texto(
    texto: str,
    limit: ImageSearchLimit = 3,
    vehiculo_id: BsonInt | None = None,
    mantenimiento_id: BsonInt | None = None,
    estacion_id: BsonInt | None = None,
    tipo_dano: str | None = None,
) -> list[str | Image]:
    """Busca imágenes similares al texto y devuelve su contenido de imagen nativo."""
    parametros = {
        "limit": limit,
        "vehiculo_id": vehiculo_id,
        "mantenimiento_id": mantenimiento_id,
        "estacion_id": estacion_id,
        "tipo_dano": tipo_dano,
    }
    resultados = _ejecutar_busqueda_imagenes(
        tipo_consulta="VECTORIAL_IMAGEN",
        herramienta="buscar_imagenes_por_texto",
        texto_pregunta=texto,
        imagen_origen=None,
        parametros=parametros,
        accion=lambda: vector_search_service.buscar_imagenes_por_texto(
            texto,
            limit=limit,
            vehiculo_id=vehiculo_id,
            mantenimiento_id=mantenimiento_id,
            estacion_id=estacion_id,
            tipo_dano=tipo_dano,
        ),
    )
    return _adjuntar_imagenes_a_resultados(resultados)


def _buscar_por_imagen(
    method: Callable[..., list[ImagenResultadoBusquedaDTO]],
    *,
    imagen_id: BsonInt | None,
    imagen_url: str | None,
    ruta_archivo: str | None,
    limit: ImageSearchLimit,
    vehiculo_id: BsonInt | None,
    mantenimiento_id: BsonInt | None,
    estacion_id: BsonInt | None,
    tipo_dano: str | None,
) -> list[ImagenResultadoBusquedaDTO]:
    return method(
        imagen_id=imagen_id,
        imagen_url=imagen_url,
        ruta_archivo=ruta_archivo,
        limit=limit,
        vehiculo_id=vehiculo_id,
        mantenimiento_id=mantenimiento_id,
        estacion_id=estacion_id,
        tipo_dano=tipo_dano,
    )


def _imagen_origen(
    *, imagen_id: BsonInt | None, imagen_url: str | None, ruta_archivo: str | None
) -> str:
    if imagen_id is not None:
        return f"imagen_id:{imagen_id}"
    if imagen_url is not None:
        return "imagen_url"
    if ruta_archivo is not None:
        return "archivo_local"
    return "sin_origen"


@mcp.tool(annotations={"readOnlyHint": True, "destructiveHint": False})
@manejar_errores_mcp
def buscar_imagenes_similares(
    imagen_id: BsonInt | None = None,
    imagen_url: str | None = None,
    ruta_archivo: str | None = None,
    limit: ImageSearchLimit = 3,
    vehiculo_id: BsonInt | None = None,
    mantenimiento_id: BsonInt | None = None,
    estacion_id: BsonInt | None = None,
    tipo_dano: str | None = None,
) -> list[str | Image]:
    """Busca imágenes similares a una imagen fuente y las devuelve inline."""
    origen = _imagen_origen(
        imagen_id=imagen_id, imagen_url=imagen_url, ruta_archivo=ruta_archivo
    )
    parametros = {
        "limit": limit,
        "source_type": origen,
        "vehiculo_id": vehiculo_id,
        "mantenimiento_id": mantenimiento_id,
        "estacion_id": estacion_id,
        "tipo_dano": tipo_dano,
    }
    resultados = _ejecutar_busqueda_imagenes(
        tipo_consulta="VECTORIAL_IMAGEN",
        herramienta="buscar_imagenes_similares",
        texto_pregunta=None,
        imagen_origen=origen,
        parametros=parametros,
        accion=lambda: _buscar_por_imagen(
            vector_search_service.buscar_imagenes_similares,
            imagen_id=imagen_id,
            imagen_url=imagen_url,
            ruta_archivo=ruta_archivo,
            limit=limit,
            vehiculo_id=vehiculo_id,
            mantenimiento_id=mantenimiento_id,
            estacion_id=estacion_id,
            tipo_dano=tipo_dano,
        ),
    )
    return _adjuntar_imagenes_a_resultados(resultados)


@mcp.tool(annotations={"readOnlyHint": True, "destructiveHint": False})
@manejar_errores_mcp
def buscar_texto_por_imagen(
    imagen_id: BsonInt | None = None,
    imagen_url: str | None = None,
    ruta_archivo: str | None = None,
    limit: ImageSearchLimit = 3,
    vehiculo_id: BsonInt | None = None,
    mantenimiento_id: BsonInt | None = None,
    estacion_id: BsonInt | None = None,
    tipo_dano: str | None = None,
) -> list[ImagenResultadoBusquedaDTO]:
    """Busca descripciones relacionadas usando una imagen como consulta visual."""
    origen = _imagen_origen(
        imagen_id=imagen_id, imagen_url=imagen_url, ruta_archivo=ruta_archivo
    )
    parametros = {
        "limit": limit,
        "source_type": origen,
        "vehiculo_id": vehiculo_id,
        "mantenimiento_id": mantenimiento_id,
        "estacion_id": estacion_id,
        "tipo_dano": tipo_dano,
    }
    return _ejecutar_busqueda_imagenes(
        tipo_consulta="VECTORIAL_TEXTO_POR_IMAGEN",
        herramienta="buscar_texto_por_imagen",
        texto_pregunta=None,
        imagen_origen=origen,
        parametros=parametros,
        accion=lambda: _buscar_por_imagen(
            vector_search_service.buscar_texto_por_imagen,
            imagen_id=imagen_id,
            imagen_url=imagen_url,
            ruta_archivo=ruta_archivo,
            limit=limit,
            vehiculo_id=vehiculo_id,
            mantenimiento_id=mantenimiento_id,
            estacion_id=estacion_id,
            tipo_dano=tipo_dano,
        ),
    )
