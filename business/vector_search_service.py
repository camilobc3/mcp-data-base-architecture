from __future__ import annotations

import os

from business.embeddings.clip_embedder import ClipMultimodalEmbedder
from business.embeddings.contracts import MultimodalEmbedder, TextEmbedder
from business.embeddings.sentence_transformer import SentenceTransformerTextEmbedder
from business.embeddings.validation import validate_embedding
from data.documento_chunk_repository import DocumentoChunkRepository
from data.imagen_repository import ImagenRepository
from models.dto.busqueda_vectorial.documento_resultado_dto import DocumentoResultadoBusquedaDTO
from models.dto.busqueda_vectorial.imagen_resultado_dto import ImagenResultadoBusquedaDTO
from models.mappers.busqueda_vectorial.documento_resultado_busqueda_mapper import (
    DocumentoResultadoBusquedaMapper,
)
from models.mappers.busqueda_vectorial.imagen_resultado_busqueda_mapper import (
    ImagenResultadoBusquedaMapper,
)


class VectorSearchService:
    def __init__(
        self,
        chunk_repository: DocumentoChunkRepository | None = None,
        image_repository: ImagenRepository | None = None,
        text_embedder: TextEmbedder | None = None,
        multimodal_embedder: MultimodalEmbedder | None = None,
    ) -> None:
        self.chunk_repository = chunk_repository or DocumentoChunkRepository()
        self.image_repository = image_repository or ImagenRepository()
        self.text_embedder = text_embedder or SentenceTransformerTextEmbedder()
        self.multimodal_embedder = multimodal_embedder or ClipMultimodalEmbedder()
        self.chunk_index_name = os.getenv(
            "MONGO_CHUNKS_VECTOR_INDEX", "vs_chunks_documentos_embedding"
        )
        self.image_index_name = os.getenv(
            "MONGO_IMAGENES_VECTOR_INDEX", "vs_imagenes_embedding_imagen"
        )

    @staticmethod
    def _validate_query(query: str, label: str) -> str:
        if not isinstance(query, str) or not query.strip():
            raise ValueError(f"{label} debe ser un texto no vacío")
        return query.strip()

    @staticmethod
    def _validate_string_filter(value: str | None, label: str) -> str | None:
        if value is not None and (not isinstance(value, str) or not value.strip()):
            raise ValueError(f"{label} debe ser un texto no vacío")
        return value.strip() if value is not None else None

    @staticmethod
    def _result_filters(
        *,
        vehiculo_id: int | None,
        mantenimiento_id: int | None,
        estacion_id: int | None,
        tipo_dano: str | None,
    ) -> dict[str, int | str]:
        return {
            field: value
            for field, value in {
                "metadata.vehiculo_id": vehiculo_id,
                "metadata.mantenimiento_id": mantenimiento_id,
                "metadata.estacion_id": estacion_id,
                "metadata.tipo_dano": VectorSearchService._validate_string_filter(
                    tipo_dano, "tipo_dano"
                ),
            }.items()
            if value is not None
        }

    @staticmethod
    def _single_embedding(vectors: list[list[float]], *, dimensions: int, name: str) -> list[float]:
        if len(vectors) != 1:
            raise ValueError(f"El modelo de embeddings no devolvió un vector para {name}")
        return validate_embedding(vectors[0], expected_dim=dimensions, name=name)

    def buscar_documentos(
        self,
        query: str,
        *,
        limit: int = 5,
        estrategia_chunking: str | None = None,
        vehiculo_id: int | None = None,
        estacion_id: int | None = None,
        tipo_dano_relacionado: str | None = None,
        tipo_documento: str | None = None,
        modalidad: str | None = None,
    ) -> list[DocumentoResultadoBusquedaDTO]:
        normalized_query = self._validate_query(query, "query")
        filters = {
            field: value
            for field, value in {
                "estrategia_chunking": self._validate_string_filter(
                    estrategia_chunking, "estrategia_chunking"
                ),
                "vehiculo_id": vehiculo_id,
                "estacion_id": estacion_id,
                "tipo_dano_relacionado": self._validate_string_filter(
                    tipo_dano_relacionado, "tipo_dano_relacionado"
                ),
                "tipo_documento": self._validate_string_filter(tipo_documento, "tipo_documento"),
                "modalidad": self._validate_string_filter(modalidad, "modalidad"),
            }.items()
            if value is not None
        }
        vector = self._single_embedding(
            self.text_embedder.embed_texts([normalized_query]),
            dimensions=384,
            name="query_embedding",
        )
        documents = self.chunk_repository.buscar_vectorial(
            vector,
            index_name=self.chunk_index_name,
            limit=limit,
            filters=filters,
        )
        return DocumentoResultadoBusquedaMapper.toResponseDTOList(documents)

    def buscar_imagenes_por_texto(
        self,
        texto: str,
        *,
        limit: int = 5,
        vehiculo_id: int | None = None,
        mantenimiento_id: int | None = None,
        estacion_id: int | None = None,
        tipo_dano: str | None = None,
    ) -> list[ImagenResultadoBusquedaDTO]:
        normalized_text = self._validate_query(texto, "texto")
        vector = self._single_embedding(
            self.multimodal_embedder.embed_captions([normalized_text]),
            dimensions=512,
            name="embedding_texto",
        )
        documents = self.image_repository.buscar_vectorial(
            vector,
            index_name=self.image_index_name,
            path="embedding_texto",
            limit=limit,
            filters=self._result_filters(
                vehiculo_id=vehiculo_id,
                mantenimiento_id=mantenimiento_id,
                estacion_id=estacion_id,
                tipo_dano=tipo_dano,
            ),
        )
        return ImagenResultadoBusquedaMapper.toResponseDTOList(documents)

    def _image_query_vector(
        self,
        *,
        imagen_id: int | None,
        imagen_url: str | None,
        ruta_archivo: str | None,
    ) -> list[float]:
        supplied_sources = sum(value is not None for value in (imagen_id, imagen_url, ruta_archivo))
        if supplied_sources != 1:
            raise ValueError("Indica exactamente uno de imagen_id, imagen_url o ruta_archivo")

        if imagen_id is not None:
            image = self.image_repository.obtener_embedding_imagen(imagen_id)
            if image is None:
                raise ValueError(f"No existe una imagen con id {imagen_id}")
            vector = image.embedding_imagen
            if vector is None:
                raise ValueError(f"La imagen {imagen_id} no tiene embedding_imagen")
            return validate_embedding(vector, expected_dim=512, name="embedding_imagen")

        source = imagen_url if imagen_url is not None else ruta_archivo
        if not isinstance(source, str) or not source.strip():
            raise ValueError("La URL o ruta de imagen debe ser un texto no vacío")
        return self._single_embedding(
            self.multimodal_embedder.embed_images([source.strip()]),
            dimensions=512,
            name="embedding_imagen",
        )

    def buscar_imagenes_similares(
        self,
        *,
        imagen_id: int | None = None,
        imagen_url: str | None = None,
        ruta_archivo: str | None = None,
        limit: int = 5,
        vehiculo_id: int | None = None,
        mantenimiento_id: int | None = None,
        estacion_id: int | None = None,
        tipo_dano: str | None = None,
    ) -> list[ImagenResultadoBusquedaDTO]:
        vector = self._image_query_vector(
            imagen_id=imagen_id,
            imagen_url=imagen_url,
            ruta_archivo=ruta_archivo,
        )
        documents = self.image_repository.buscar_vectorial(
            vector,
            index_name=self.image_index_name,
            path="embedding_imagen",
            limit=limit,
            filters=self._result_filters(
                vehiculo_id=vehiculo_id,
                mantenimiento_id=mantenimiento_id,
                estacion_id=estacion_id,
                tipo_dano=tipo_dano,
            ),
        )
        return ImagenResultadoBusquedaMapper.toResponseDTOList(documents)

    def buscar_texto_por_imagen(
        self,
        *,
        imagen_id: int | None = None,
        imagen_url: str | None = None,
        ruta_archivo: str | None = None,
        limit: int = 5,
        vehiculo_id: int | None = None,
        mantenimiento_id: int | None = None,
        estacion_id: int | None = None,
        tipo_dano: str | None = None,
    ) -> list[ImagenResultadoBusquedaDTO]:
        vector = self._image_query_vector(
            imagen_id=imagen_id,
            imagen_url=imagen_url,
            ruta_archivo=ruta_archivo,
        )
        documents = self.image_repository.buscar_vectorial(
            vector,
            index_name=self.image_index_name,
            path="embedding_texto",
            limit=limit,
            filters=self._result_filters(
                vehiculo_id=vehiculo_id,
                mantenimiento_id=mantenimiento_id,
                estacion_id=estacion_id,
                tipo_dano=tipo_dano,
            ),
        )
        return ImagenResultadoBusquedaMapper.toResponseDTOList(documents)
