from typing import Annotated

from collections.abc import Callable
from pydantic import Field
from fastmcp.utilities.types import Image

from models.dto.busqueda_vectorial.documento_resultado_dto import DocumentoResultadoBusquedaDTO
from models.dto.busqueda_vectorial.documento_resultado_hibrido_dto import (
    DocumentoResultadoHibridoDTO,
)
from models.dto.busqueda_vectorial.imagen_resultado_dto import ImagenResultadoBusquedaDTO
from models.dto.tipos_dto import BsonInt

from ..errors import manejar_errores_mcp
from ..orchestrator import imagen_visual_service, mcp, vector_search_service

VectorLimit = Annotated[int, Field(strict=True, ge=1, le=100)]
ImageSearchLimit = Annotated[int, Field(strict=True, ge=1, le=3)]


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
    return vector_search_service.buscar_documentos(
        query,
        limit=limit,
        estrategia_chunking=estrategia_chunking,
        vehiculo_id=vehiculo_id,
        estacion_id=estacion_id,
        tipo_dano_relacionado=tipo_dano_relacionado,
        tipo_documento=tipo_documento,
        modalidad=modalidad,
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
    return vector_search_service.buscar_documentos_hibrida(
        query,
        limit=limit,
        estrategia_chunking=estrategia_chunking,
        vehiculo_id=vehiculo_id,
        estacion_id=estacion_id,
        tipo_dano_relacionado=tipo_dano_relacionado,
        tipo_documento=tipo_documento,
        modalidad=modalidad,
    )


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
    resultados = vector_search_service.buscar_imagenes_por_texto(
        texto,
        limit=limit,
        vehiculo_id=vehiculo_id,
        mantenimiento_id=mantenimiento_id,
        estacion_id=estacion_id,
        tipo_dano=tipo_dano,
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
    resultados = _buscar_por_imagen(
        vector_search_service.buscar_imagenes_similares,
        imagen_id=imagen_id,
        imagen_url=imagen_url,
        ruta_archivo=ruta_archivo,
        limit=limit,
        vehiculo_id=vehiculo_id,
        mantenimiento_id=mantenimiento_id,
        estacion_id=estacion_id,
        tipo_dano=tipo_dano,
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
    return _buscar_por_imagen(
        vector_search_service.buscar_texto_por_imagen,
        imagen_id=imagen_id,
        imagen_url=imagen_url,
        ruta_archivo=ruta_archivo,
        limit=limit,
        vehiculo_id=vehiculo_id,
        mantenimiento_id=mantenimiento_id,
        estacion_id=estacion_id,
        tipo_dano=tipo_dano,
    )
