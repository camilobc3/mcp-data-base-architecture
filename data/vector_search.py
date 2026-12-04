from __future__ import annotations

import math
import os
from collections.abc import Mapping
from typing import Any

from pymongo.collection import Collection


def execute_vector_search(
    collection: Collection[Any],
    *,
    index_name: str,
    path: str,
    query_vector: list[float],
    expected_dimensions: int,
    limit: int,
    filters: Mapping[str, int | str],
    allowed_filter_fields: frozenset[str],
    projection: Mapping[str, int],
) -> list[dict[str, Any]]:
    if not isinstance(index_name, str) or not index_name.strip():
        raise ValueError("El nombre del índice vectorial no puede estar vacío")
    if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 100:
        raise ValueError("limit debe ser un entero entre 1 y 100")
    if not isinstance(query_vector, list) or len(query_vector) != expected_dimensions:
        raise ValueError(f"query_vector debe tener dimensión {expected_dimensions}")
    vector: list[float] = []
    for position, value in enumerate(query_vector):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"query_vector[{position}] debe ser numérico")
        value = float(value)
        if not math.isfinite(value):
            raise ValueError(f"query_vector[{position}] debe ser finito")
        vector.append(value)

    filter_stages = []
    for field, value in filters.items():
        if field not in allowed_filter_fields:
            raise ValueError(f"Campo de filtro vectorial no permitido: {field}")
        if value is not None:
            if isinstance(value, bool) or not isinstance(value, (int, str)):
                raise ValueError(f"Valor de filtro vectorial no válido: {field}")
            if isinstance(value, str) and not value.strip():
                raise ValueError(f"Valor de filtro vectorial vacío: {field}")
            filter_stages.append({field: {"$eq": value}})

    vector_stage: dict[str, Any] = {
        "index": index_name,
        "path": path,
        "queryVector": vector,
        "numCandidates": max(100, limit * 20),
        "limit": limit,
    }
    if filter_stages:
        vector_stage["filter"] = (
            filter_stages[0]
            if len(filter_stages) == 1
            else {"$and": filter_stages}
        )

    projection_stage = dict(projection)
    projection_stage["score"] = {"$meta": "vectorSearchScore"}
    pipeline = [
        {"$vectorSearch": vector_stage},
        {"$project": projection_stage},
    ]
    cursor = collection.aggregate(
        pipeline,
        maxTimeMS=int(os.getenv("MONGO_QUERY_TIMEOUT_MS", "5000")),
        allowDiskUse=False,
    )
    with cursor:
        return list(cursor)


def execute_text_search(
    collection: Collection[Any],
    *,
    query: str,
    limit: int,
    filters: Mapping[str, int | str],
    allowed_filter_fields: frozenset[str],
    projection: Mapping[str, int],
) -> list[dict[str, Any]]:
    if not isinstance(query, str) or not query.strip():
        raise ValueError("query debe ser un texto no vacío")
    if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 100:
        raise ValueError("limit debe ser un entero entre 1 y 100")

    text_filter: dict[str, Any] = {"$text": {"$search": query.strip()}}
    for field, value in filters.items():
        if field not in allowed_filter_fields:
            raise ValueError(f"Campo de filtro textual no permitido: {field}")
        if isinstance(value, bool) or not isinstance(value, (int, str)):
            raise ValueError(f"Valor de filtro textual no válido: {field}")
        if isinstance(value, str) and not value.strip():
            raise ValueError(f"Valor de filtro textual vacío: {field}")
        text_filter[field] = value

    projection_stage = dict(projection)
    projection_stage["score"] = {"$meta": "textScore"}
    cursor = collection.find(
        text_filter,
        projection_stage,
        max_time_ms=int(os.getenv("MONGO_QUERY_TIMEOUT_MS", "5000")),
    )
    try:
        return list(
            cursor.sort([("score", {"$meta": "textScore"})]).limit(limit)
        )
    finally:
        cursor.close()
