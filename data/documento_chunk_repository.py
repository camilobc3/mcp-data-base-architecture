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

    def listar_contenido_para_verificacion(
        self, *, limit: int = 1000, offset: int = 0
    ) -> list[dict[str, Any]]:
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 1000:
            raise ValueError("limit debe ser un entero entre 1 y 1000")
        if isinstance(offset, bool) or not isinstance(offset, int) or offset < 0:
            raise ValueError("offset debe ser un entero no negativo")
        cursor = (
            self.collection.find(
                {},
                {"_id": 1, "doc_id": 1, "titulo_seccion": 1, "contenido_chunk": 1},
            )
            .sort("_id", 1)
            .skip(offset)
            .limit(limit)
            .max_time_ms(int(os.getenv("MONGO_QUERY_TIMEOUT_MS", "5000")))
        )
        with cursor:
            return list(cursor)
