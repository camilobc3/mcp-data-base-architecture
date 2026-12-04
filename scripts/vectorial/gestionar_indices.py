from __future__ import annotations

import argparse
import json
import os
import sys
import time
from collections.abc import Mapping
from typing import Any

from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.collection import Collection


CHUNK_VECTOR_FIELDS = [
    {"type": "vector", "path": "embedding", "numDimensions": 384, "similarity": "cosine"},
    {"type": "filter", "path": "estrategia_chunking"},
    {"type": "filter", "path": "vehiculo_id"},
    {"type": "filter", "path": "estacion_id"},
    {"type": "filter", "path": "tipo_dano_relacionado"},
    {"type": "filter", "path": "tipo_documento"},
    {"type": "filter", "path": "modalidad"},
]

IMAGE_VECTOR_FIELDS = [
    {"type": "vector", "path": "embedding_imagen", "numDimensions": 512, "similarity": "cosine"},
    {"type": "vector", "path": "embedding_texto", "numDimensions": 512, "similarity": "cosine"},
    {"type": "filter", "path": "metadata.vehiculo_id"},
    {"type": "filter", "path": "metadata.mantenimiento_id"},
    {"type": "filter", "path": "metadata.estacion_id"},
    {"type": "filter", "path": "metadata.tipo_dano"},
]

TEXT_INDEX_NAME = "contenido_chunk_text"
TEXT_INDEX_LANGUAGE = "spanish"
TEXT_INDEX_LANGUAGE_FIELD = "language"


def _definition(fields: list[dict[str, Any]]) -> dict[str, Any]:
    return {"fields": fields}


def _canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def _readiness_status(index: Mapping[str, Any]) -> str:
    status = str(index.get("status", "UNKNOWN"))
    if status == "READY" and index.get("queryable") is False:
        return "NOT_QUERYABLE"
    return status


def _find_search_index(collection: Collection[Any], name: str) -> Mapping[str, Any] | None:
    return next(iter(collection.list_search_indexes(name=name)), None)


def _find_equivalent_search_index(
    collection: Collection[Any],
    definition: dict[str, Any],
) -> Mapping[str, Any] | None:
    for index in collection.list_search_indexes():
        current_definition = index.get("latestDefinition", index.get("definition"))
        if current_definition is not None and _canonical_json(current_definition) == _canonical_json(definition):
            return index
    return None


def _wait_until_ready(
    collection: Collection[Any],
    name: str,
    definition: dict[str, Any],
    wait_seconds: int,
) -> Mapping[str, Any] | None:
    deadline = time.monotonic() + wait_seconds
    while True:
        index = _find_search_index(collection, name)
        if index is None:
            if time.monotonic() >= deadline:
                return None
            time.sleep(2)
            continue
        current_definition = index.get("latestDefinition", index.get("definition"))
        if current_definition is None:
            raise RuntimeError(f"No se pudo verificar la definición del índice {name}.")
        if _canonical_json(current_definition) != _canonical_json(definition):
            raise RuntimeError(f"El índice {name} existe, pero su definición no coincide; no se modificó.")
        if index.get("status") == "READY" and index.get("queryable", True):
            return index
        if time.monotonic() >= deadline:
            return index
        time.sleep(2)


def _ensure_search_index(
    collection: Collection[Any],
    name: str,
    definition: dict[str, Any],
    *,
    apply: bool,
    wait_seconds: int,
) -> str:
    existing = _find_search_index(collection, name)
    if existing is not None:
        current_definition = existing.get("latestDefinition", existing.get("definition"))
        if current_definition is None:
            raise RuntimeError(f"No se pudo verificar la definición del índice {name}.")
        if _canonical_json(current_definition) != _canonical_json(definition):
            raise RuntimeError(f"El índice {name} existe con otra definición; no se modificó.")
        if existing.get("status") == "READY" and existing.get("queryable", True):
            return "READY"
        if not apply:
            return _readiness_status(existing)
        completed = _wait_until_ready(collection, name, definition, wait_seconds)
        return _readiness_status(completed) if completed else "MISSING"

    equivalent = _find_equivalent_search_index(collection, definition)
    if equivalent is not None:
        return f"NAME_MISMATCH:{equivalent.get('name', 'unnamed')}"

    if not apply:
        return "MISSING"

    collection.create_search_index(model={"name": name, "definition": definition})
    completed = _wait_until_ready(collection, name, definition, wait_seconds)
    return _readiness_status(completed) if completed else "MISSING"


def _text_index_status(
    collection: Collection[Any],
    *,
    apply: bool,
    rebuild: bool = False,
) -> str:
    indexes = collection.index_information()
    matching_indexes = [
        (name, details)
        for name, details in indexes.items()
        if _has_text_index_field(details, "contenido_chunk")
    ]
    if matching_indexes:
        if len(matching_indexes) > 1:
            raise RuntimeError("Se encontraron varios índices de texto para contenido_chunk.")
        name, details = matching_indexes[0]
        language = details.get("default_language", "english")
        if language == TEXT_INDEX_LANGUAGE:
            return "READY"
        if not rebuild:
            return f"LANGUAGE_MISMATCH:{language}"
        collection.drop_index(name)
        collection.create_index(
            [("contenido_chunk", "text")],
            name=TEXT_INDEX_NAME,
            default_language=TEXT_INDEX_LANGUAGE,
            language_override=TEXT_INDEX_LANGUAGE_FIELD,
        )
        return "READY"

    has_existing_text_index = any(
        any(kind == "text" for _, kind in details.get("key", []))
        for details in indexes.values()
    )
    if has_existing_text_index:
        return "CONFLICT"
    if not apply:
        return "MISSING"
    collection.create_index(
        [("contenido_chunk", "text")],
        name=TEXT_INDEX_NAME,
        default_language=TEXT_INDEX_LANGUAGE,
        language_override=TEXT_INDEX_LANGUAGE_FIELD,
    )
    return "READY"


def _has_text_index_field(details: Mapping[str, Any], field: str) -> bool:
    weights = details.get("weights")
    if isinstance(weights, Mapping):
        return dict(weights) == {field: 1}
    return list(details.get("key", [])) == [(field, "text")]


def _has_traditional_index(collection: Collection[Any], expected_key: list[tuple[str, Any]]) -> bool:
    if len(expected_key) == 1 and expected_key[0][1] == "text":
        return any(
            _has_text_index_field(details, expected_key[0][0])
            for details in collection.index_information().values()
        )
    return any(list(details.get("key", [])) == expected_key for details in collection.index_information().values())


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Verifica o crea los índices compatibles con el esquema actual."
    )
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument(
        "--apply",
        action="store_true",
        help="Crea los índices que faltan; sin esta opción solo verifica.",
    )
    actions.add_argument(
        "--rebuild-spanish-text-index",
        action="store_true",
        help=(
            "Recrea únicamente el índice de texto de chunks con idioma español; "
            "no modifica los índices vectoriales."
        ),
    )
    parser.add_argument(
        "--wait-seconds",
        type=int,
        default=300,
        help="Tiempo máximo de espera para que Atlas marque los índices como READY.",
    )
    args = parser.parse_args()
    if args.wait_seconds < 0:
        parser.error("--wait-seconds no puede ser negativo")

    load_dotenv()
    database_name = os.getenv("MONGO_DATABASE", "TransMasivo")
    chunk_collection_name = os.getenv("MONGO_CHUNKS_DOCUMENTOS_COLLECTION", "chunks_documentos")
    image_collection_name = os.getenv("MONGO_IMAGENES_COLLECTION", "imagenes")
    original_collection_name = os.getenv("MONGO_DOCUMENTOS_ORIGINALES_COLLECTION", "documentos_originales")
    chunk_index_name = os.getenv("MONGO_CHUNKS_VECTOR_INDEX", "vs_chunks_documentos_embedding")
    image_index_name = os.getenv("MONGO_IMAGENES_VECTOR_INDEX", "vs_imagenes_embedding_imagen")
    client = MongoClient(
        os.getenv("MONGO_URI", "mongodb://localhost:27017"),
        serverSelectionTimeoutMS=int(os.getenv("MONGO_SERVER_SELECTION_TIMEOUT_MS", "5000")),
        socketTimeoutMS=int(os.getenv("MONGO_SOCKET_TIMEOUT_MS", "10000")),
        tz_aware=True,
    )
    try:
        database = client[database_name]
        index_results = [
            (
                f"{chunk_collection_name}.{chunk_index_name}",
                _ensure_search_index(
                    database[chunk_collection_name],
                    chunk_index_name,
                    _definition(CHUNK_VECTOR_FIELDS),
                    apply=args.apply,
                    wait_seconds=args.wait_seconds,
                ),
            ),
            (
                f"{image_collection_name}.{image_index_name}",
                _ensure_search_index(
                    database[image_collection_name],
                    image_index_name,
                    _definition(IMAGE_VECTOR_FIELDS),
                    apply=args.apply,
                    wait_seconds=args.wait_seconds,
                ),
            ),
        ]
        text_status = _text_index_status(
            database[chunk_collection_name],
            apply=args.apply,
            rebuild=args.rebuild_spanish_text_index,
        )
        legacy_statuses = [
            (
                f"{collection_name}.{{fecha: 1, idioma: 1}}",
                _has_traditional_index(
                    database[collection_name],
                    [("fecha", 1), ("idioma", 1)],
                ),
            )
            for collection_name in (chunk_collection_name, original_collection_name)
        ]
        legacy_text_statuses = [
            (
                f"{collection_name}.contenido_texto (texto)",
                _has_traditional_index(database[collection_name], [("contenido_texto", "text")]),
            )
            for collection_name in (chunk_collection_name, original_collection_name)
        ]
    finally:
        client.close()

    for name, status in index_results:
        print(f"{name}: {status}")
    print(f"{chunk_collection_name}.contenido_chunk (índice de texto): {text_status}")
    for name, exists in legacy_statuses + legacy_text_statuses:
        print(f"{name}: {'READY' if exists else 'MISSING'}")
    print(
        "Los índices tradicionales heredados solo se verifican: las entidades actuales "
        "no escriben esos campos y el provisionador no los crea."
    )

    statuses = [status for _, status in index_results] + [text_status]
    return 0 if all(status == "READY" for status in statuses) else 1


if __name__ == "__main__":
    sys.exit(main())
