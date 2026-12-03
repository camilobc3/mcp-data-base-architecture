from __future__ import annotations

import os
from collections.abc import Mapping
from typing import Any

from pymongo import MongoClient

from data.entity_document import from_document
from models.entity.busqueda_vectorial.imagen_embedding_busqueda_entity import (
    ImagenEmbeddingBusquedaEntity,
)
from models.entity.busqueda_vectorial.imagen_resultado_busqueda_entity import (
    ImagenResultadoBusquedaEntity,
)

from .vector_search import execute_vector_search
from .mongo_repository import MongoRepository


class ImagenRepository(MongoRepository):
    def __init__(
        self,
        database_name: str | None = None,
        mongo_uri: str | None = None,
        client: MongoClient[Any] | None = None,
    ) -> None:
        super().__init__(
            collection_name=os.getenv("MONGO_IMAGENES_COLLECTION", "imagenes"),
            database_name=database_name,
            mongo_uri=mongo_uri,
            client=client,
        )

    def buscar_vectorial(
        self,
        query_vector: list[float],
        *,
        index_name: str,
        path: str,
        limit: int,
        filters: Mapping[str, int | str],
    ) -> list[ImagenResultadoBusquedaEntity]:
        if path not in {"embedding_imagen", "embedding_texto"}:
            raise ValueError("Campo vectorial de imágenes no permitido")
        documents = execute_vector_search(
            self.collection,
            index_name=index_name,
            path=path,
            query_vector=query_vector,
            expected_dimensions=512,
            limit=limit,
            filters=filters,
            allowed_filter_fields=frozenset({
                "metadata.vehiculo_id",
                "metadata.mantenimiento_id",
                "metadata.estacion_id",
                "metadata.tipo_dano",
            }),
            projection={
                "_id": 1,
                "codigo_imagen": 1,
                "titulo": 1,
                "descripcion": 1,
                "url_storage": 1,
                "mime_type": 1,
                "etiquetas": 1,
                "metadata": 1,
            },
        )
        return [
            from_document(ImagenResultadoBusquedaEntity, document)
            for document in documents
        ]

    def obtener_embedding_imagen(
        self,
        image_id: int,
    ) -> ImagenEmbeddingBusquedaEntity | None:
        document = self.collection.find_one(
            {"_id": self._normalize_id(image_id)},
            {"embedding_imagen": 1},
        )
        if document is None:
            return None
        return from_document(
            ImagenEmbeddingBusquedaEntity,
            {"embedding_imagen": document.get("embedding_imagen")},
        )
