from typing import Annotated

from collections.abc import Callable
from pydantic import Field

from models.dto.busqueda_vectorial.documento_resultado_dto import DocumentoResultadoBusquedaDTO
from models.dto.busqueda_vectorial.documento_resultado_hibrido_dto import (
    DocumentoResultadoHibridoDTO,
)
from models.dto.busqueda_vectorial.imagen_resultado_dto import ImagenResultadoBusquedaDTO
from models.dto.tipos_dto import BsonInt

from ..errors import manejar_errores_mcp
from ..orchestrator import mcp, vector_search_service

VectorLimit = Annotated[int, Field(strict=True, ge=1, le=100)]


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
    limit: VectorLimit = 5,
    vehiculo_id: BsonInt | None = None,
    mantenimiento_id: BsonInt | None = None,
    estacion_id: BsonInt | None = None,
    tipo_dano: str | None = None,
) -> list[ImagenResultadoBusquedaDTO]:
    """Busca imágenes cuya descripción sea semánticamente similar al texto."""
    return vector_search_service.buscar_imagenes_por_texto(
        texto,
        limit=limit,
        vehiculo_id=vehiculo_id,
        mantenimiento_id=mantenimiento_id,
        estacion_id=estacion_id,
        tipo_dano=tipo_dano,
    )


def _buscar_por_imagen(
    method: Callable[..., list[ImagenResultadoBusquedaDTO]],
    *,
    imagen_id: BsonInt | None,
    imagen_url: str | None,
    ruta_archivo: str | None,
    limit: VectorLimit,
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
    limit: VectorLimit = 5,
    vehiculo_id: BsonInt | None = None,
    mantenimiento_id: BsonInt | None = None,
    estacion_id: BsonInt | None = None,
    tipo_dano: str | None = None,
) -> list[ImagenResultadoBusquedaDTO]:
    """Busca imágenes similares por ID existente, URL o ruta de archivo local."""
    return _buscar_por_imagen(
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


@mcp.tool(annotations={"readOnlyHint": True, "destructiveHint": False})
@manejar_errores_mcp
def buscar_texto_por_imagen(
    imagen_id: BsonInt | None = None,
    imagen_url: str | None = None,
    ruta_archivo: str | None = None,
    limit: VectorLimit = 5,
    vehiculo_id: BsonInt | None = None,
    mantenimiento_id: BsonInt | None = None,
    estacion_id: BsonInt | None = None,
    tipo_dano: str | None = None,
) -> list[ImagenResultadoBusquedaDTO]:
    """Busca descripciones relacionadas usando embedding de imagen como consulta."""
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
