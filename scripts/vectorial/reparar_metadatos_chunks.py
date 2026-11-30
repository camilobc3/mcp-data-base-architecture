from __future__ import annotations

import argparse
import json
import os
import re
import unicodedata
from collections.abc import Callable, Iterable
from typing import Any

from dotenv import load_dotenv
from pymongo import MongoClient

from data.documento_chunk_repository import DocumentoChunkRepository
from data.estacion_repository import EstacionRepository
from data.vehiculo_repository import VehiculoRepository


TARGET_FIELDS = ("tipo_dano_relacionado", "vehiculo_id", "estacion_id")
_DAMAGE_LABEL = re.compile(
    r"(?:falla asociada|tipo de dano relacionado|tipo de dano|dano relacionado)"
    r"\s*:\s*([^.;]+)"
)
_NUMBERED_REFERENCE_PATTERNS = {
    "station": re.compile(
        r"\bestacion(?:es)?\s*"
        r"(?:\(\s*(?:id\s*)?(\d+)\s*\)|(?:(?:id|numero|nro|no)\s*)?[:#=-]?\s*(\d+))"
        r"((?:\s*(?:y|e|a|,)\s*\d+)*)"
    ),
    "vehicle": re.compile(
        r"\b(?:vehiculo(?:s)?|unidad(?:es)?)\s*"
        r"(?:\(\s*(?:id\s*)?(\d+)\s*\)|(?:(?:id|numero|nro|no)\s*)?[:#=-]?\s*(\d+))"
        r"((?:\s*(?:y|e|a|,)\s*\d+)*)"
    ),
}
_NUMBER_PATTERN = re.compile(r"\d+")
_VEHICLE_DETAIL_KEYS = {"placa", "numero_cabina", "identificador", "codigo", "serial"}
_PREVIEW_LIMIT = 50


def _ascii_fold(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value.casefold())
    return "".join(char for char in normalized if not unicodedata.combining(char))


def _normalize_phrase(value: str) -> str:
    return " ".join(re.sub(r"[^a-z0-9]+", " ", _ascii_fold(value)).split())


def _normalized_lines(text: str) -> Iterable[str]:
    for line in text.splitlines():
        yield _ascii_fold(line)


def _vehicle_aliases(vehicle: dict[str, Any]) -> set[str]:
    aliases: set[str] = set()
    identifier = vehicle.get("placa_o_identificador")
    if isinstance(identifier, str) and identifier.strip():
        aliases.add(identifier)

    details = vehicle.get("detalles_especificos")
    if isinstance(details, dict):
        for key in _VEHICLE_DETAIL_KEYS:
            value = details.get(key)
            if isinstance(value, str) and value.strip():
                aliases.add(value)
            elif key == "numero_cabina" and isinstance(value, int) and not isinstance(value, bool):
                aliases.add(f"cabina {value}")
    return aliases


def _build_entity_index(
    entities: Iterable[dict[str, Any]],
    aliases_for: Callable[[dict[str, Any]], set[str]],
) -> dict[str, set[int]]:
    index: dict[str, set[int]] = {}
    for entity in entities:
        entity_id = entity.get("_id")
        if isinstance(entity_id, bool) or not isinstance(entity_id, int):
            continue
        for alias in aliases_for(entity):
            normalized = _normalize_phrase(alias)
            if normalized:
                index.setdefault(normalized, set()).add(entity_id)
    return index


def _numbered_entity_ids(text: str, entity_kind: str) -> set[int]:
    normalized_text = _ascii_fold(text).replace("_", " ")
    ids: set[int] = set()
    pattern = _NUMBERED_REFERENCE_PATTERNS[entity_kind]
    for match in pattern.finditer(normalized_text):
        primary_id = match.group(1) or match.group(2)
        ids.add(int(primary_id))
        ids.update(int(value) for value in _NUMBER_PATTERN.findall(match.group(3)))
    return ids


def _resolve_mention(
    text: str,
    index: dict[str, set[int]],
    entity_kind: str,
) -> tuple[int | None, bool]:
    normalized_text = _normalize_phrase(text)
    matched_ids: set[int] = set()
    for alias, entity_ids in index.items():
        pattern = rf"(?<![a-z0-9]){re.escape(alias)}(?![a-z0-9])"
        if re.search(pattern, normalized_text):
            matched_ids.update(entity_ids)

    numbered_ids = _numbered_entity_ids(text, entity_kind)
    if numbered_ids:
        if len(numbered_ids) != 1:
            return None, True
        numbered_id = next(iter(numbered_ids))
        known_ids = set().union(*index.values()) if index else set()
        if numbered_id not in known_ids:
            return None, bool(matched_ids)
        if matched_ids and matched_ids != {numbered_id}:
            return None, True
        return numbered_id, False

    if len(matched_ids) == 1:
        return next(iter(matched_ids)), False
    return None, len(matched_ids) > 1


def _extract_damage_type(text: str) -> tuple[str | None, bool]:
    damage_types: set[str] = set()
    for line in _normalized_lines(text):
        for match in _DAMAGE_LABEL.finditer(line):
            value = _normalize_phrase(match.group(1))
            if value:
                damage_types.add(value.replace(" ", "_"))
    if len(damage_types) == 1:
        return next(iter(damage_types)), False
    return None, len(damage_types) > 1


def infer_chunk_metadata(
    chunk: dict[str, Any],
    *,
    station_index: dict[str, set[int]],
    vehicle_index: dict[str, set[int]],
) -> tuple[dict[str, Any], set[str]]:
    """Return only missing metadata values supported by unique text matches."""
    content = chunk.get("contenido_chunk")
    if not isinstance(content, str) or not content.strip():
        return {}, set()

    updates: dict[str, Any] = {}
    ambiguous: set[str] = set()

    if chunk.get("estacion_id") is None:
        value, is_ambiguous = _resolve_mention(content, station_index, "station")
        if value is not None:
            updates["estacion_id"] = value
        elif is_ambiguous:
            ambiguous.add("estacion_id")

    if chunk.get("vehiculo_id") is None:
        value, is_ambiguous = _resolve_mention(content, vehicle_index, "vehicle")
        if value is not None:
            updates["vehiculo_id"] = value
        elif is_ambiguous:
            ambiguous.add("vehiculo_id")

    if chunk.get("tipo_dano_relacionado") is None:
        value, is_ambiguous = _extract_damage_type(content)
        if value is not None:
            updates["tipo_dano_relacionado"] = value
        elif is_ambiguous:
            ambiguous.add("tipo_dano_relacionado")

    return updates, ambiguous


def repair_chunks(
    chunk_collection: Any,
    *,
    stations: list[dict[str, Any]],
    vehicles: list[dict[str, Any]],
    apply: bool = False,
    limit: int | None = None,
) -> dict[str, Any]:
    station_index = _build_entity_index(
        stations,
        lambda station: {station["nombre"]}
        if isinstance(station.get("nombre"), str)
        else set(),
    )
    vehicle_index = _build_entity_index(vehicles, _vehicle_aliases)

    query = {"$or": [{field: None} for field in TARGET_FIELDS]}
    projection = {
        "_id": 1,
        "chunk_id": 1,
        "contenido_chunk": 1,
        **{field: 1 for field in TARGET_FIELDS},
    }
    cursor = chunk_collection.find(query, projection).sort("_id", 1)
    if limit is not None:
        cursor = cursor.limit(limit)

    summary: dict[str, Any] = {
        "chunks_scanned": 0,
        "chunks_with_candidates": 0,
        "chunks_updated": 0,
        "update_conflicts": 0,
        "ambiguous_fields": {field: 0 for field in TARGET_FIELDS},
        "preview": [],
    }

    for chunk in cursor:
        summary["chunks_scanned"] += 1
        updates, ambiguous = infer_chunk_metadata(
            chunk,
            station_index=station_index,
            vehicle_index=vehicle_index,
        )
        for field in ambiguous:
            summary["ambiguous_fields"][field] += 1
        if not updates:
            continue

        summary["chunks_with_candidates"] += 1
        proposal = {
            "chunk_id": chunk.get("chunk_id"),
            "updates": updates,
        }
        if len(summary["preview"]) < _PREVIEW_LIMIT:
            summary["preview"].append(proposal)

        if apply:
            still_null = {field: None for field in updates}
            result = chunk_collection.update_one(
                {"_id": chunk["_id"], **still_null},
                {"$set": updates},
            )
            if result.modified_count:
                summary["chunks_updated"] += 1
            else:
                summary["update_conflicts"] += 1

    summary["mode"] = "apply" if apply else "dry-run"
    summary["preview_truncated"] = summary["chunks_with_candidates"] > _PREVIEW_LIMIT
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Completa metadatos de chunks usando menciones unicas de nombres o IDs."
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Escribe los cambios. Sin esta opción solo muestra una vista previa.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        help="Limita la cantidad de chunks nulos que se inspeccionan.",
    )
    args = parser.parse_args()
    if args.limit is not None and args.limit < 1:
        parser.error("--limit debe ser mayor que cero")

    load_dotenv()
    client = MongoClient(
        os.getenv("MONGO_URI", "mongodb://localhost:27017"),
        serverSelectionTimeoutMS=int(os.getenv("MONGO_SERVER_SELECTION_TIMEOUT_MS", "5000")),
        socketTimeoutMS=int(os.getenv("MONGO_SOCKET_TIMEOUT_MS", "10000")),
        tz_aware=True,
    )
    try:
        client.admin.command("ping")
        chunk_collection = DocumentoChunkRepository(client=client).collection
        station_collection = EstacionRepository(client=client).collection
        vehicle_collection = VehiculoRepository(client=client).collection
        stations = list(station_collection.find({}, {"_id": 1, "nombre": 1}))
        vehicles = list(
            vehicle_collection.find(
                {},
                {
                    "_id": 1,
                    "placa_o_identificador": 1,
                    "detalles_especificos": 1,
                },
            )
        )
        summary = repair_chunks(
            chunk_collection,
            stations=stations,
            vehicles=vehicles,
            apply=args.apply,
            limit=args.limit,
        )
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    finally:
        client.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
