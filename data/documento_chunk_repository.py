from __future__ import annotations

import os
from collections.abc import Mapping
from typing import Any

from pymongo import MongoClient

from data.entity_document import from_document
from models.entity.busqueda_vectorial.documento_resultado_busqueda_entity import (
    DocumentoResultadoBusquedaEntity,
)

from .vector_search import execute_text_search, execute_vector_search
from .mongo_repository import MongoRepository


class DocumentoChunkRepository(MongoRepository):
    _ALLOWED_FILTER_FIELDS = frozenset({
        "estrategia_chunking",
        "vehiculo_id",
        "estacion_id",
        "tipo_dano_relacionado",
        "tipo_documento",
        "modalidad",
    })

    def __init__(
        self,
        database_name: str | None = None,
        mongo_uri: str | None = None,
        client: MongoClient[Any] | None = None,
    ) -> None:
        super().__init__(
            collection_name=os.getenv("MONGO_CHUNKS_DOCUMENTOS_COLLECTION", "chunks_documentos"),
            database_name=database_name,
            mongo_uri=mongo_uri,
            client=client,
        )

    def buscar_vectorial(
        self,
        query_vector: list[float],
        *,
        index_name: str,
        limit: int,
        filters: Mapping[str, int | str],
    ) -> list[DocumentoResultadoBusquedaEntity]:
        documents = execute_vector_search(
            self.collection,
            index_name=index_name,
            path="embedding",
            query_vector=query_vector,
            expected_dimensions=384,
            limit=limit,
            filters=filters,
            allowed_filter_fields=frozenset({
                "estrategia_chunking",
                "vehiculo_id",
                "estacion_id",
                "tipo_dano_relacionado",
                "tipo_documento",
                "modalidad",
            }),
            projection={
                "_id": 1,
                "doc_id": 1,
                "chunk_id": 1,
                "titulo_seccion": 1,
                "tipo_documento": 1,
                "modalidad": 1,
                "estrategia_chunking": 1,
                "tipo_dano_relacionado": 1,
                "vehiculo_id": 1,
                "estacion_id": 1,
                "contenido_chunk": 1,
            },
        )
        return [
            from_document(DocumentoResultadoBusquedaEntity, document)
            for document in documents
        ]

    def buscar_textual(
        self,
        query: str,
        *,
        limit: int,
        filters: Mapping[str, int | str],
    ) -> list[DocumentoResultadoBusquedaEntity]:
        documents = execute_text_search(
            self.collection,
            query=query,
            limit=limit,
            filters=filters,
            allowed_filter_fields=self._ALLOWED_FILTER_FIELDS,
            projection={
                "_id": 1,
                "doc_id": 1,
                "chunk_id": 1,
                "titulo_seccion": 1,
                "tipo_documento": 1,
                "modalidad": 1,
                "estrategia_chunking": 1,
                "tipo_dano_relacionado": 1,
                "vehiculo_id": 1,
                "estacion_id": 1,
                "contenido_chunk": 1,
            },
        )
        return [
            from_document(DocumentoResultadoBusquedaEntity, document)
            for document in documents
        ]
