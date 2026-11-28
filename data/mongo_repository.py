import os
import json
import math
from collections.abc import Mapping, MutableMapping
from datetime import timezone
from typing import Any

from bson.codec_options import CodecOptions
from bson import json_util
from pymongo import MongoClient
from pymongo.collection import Collection

from .repository import Repository


# Nombres logicos del contexto TOON -> variables de coleccion existentes.
DYNAMIC_COLLECTIONS = {
    "usuarios": "MONGO_USUARIOS_COLLECTION",
    "vendedores": "MONGO_VENDEDORES_COLLECTION",
    "conductores": "MONGO_CONDUCTORES_COLLECTION",
    "mecanicos": "MONGO_MECANICOS_COLLECTION",
    "estaciones": "MONGO_ESTACIONES_COLLECTION",
    "vehiculos": "MONGO_VEHICULOS_COLLECTION",
    "rutas": "MONGO_RUTAS_COLLECTION",
    "tarjetas": "MONGO_TARJETAS_COLLECTION",
    "recargas": "MONGO_RECARGAS_COLLECTION",
    "uso_tarjeta": "MONGO_USO_TARJETA_COLLECTION",
    "turnos": "MONGO_TURNOS_COLLECTION",
    "mantenimientos": "MONGO_MANTENIMIENTOS_COLLECTION",
    "consultas": "MONGO_CONSULTAS_COLLECTION",
    "documentos_originales": "MONGO_DOCUMENTOS_ORIGINALES_COLLECTION",
    "chunks_documentos": "MONGO_CHUNKS_DOCUMENTOS_COLLECTION",
    "imagenes": "MONGO_IMAGENES_COLLECTION",
    "evaluaciones": "MONGO_EVALUACIONES_COLLECTION",
}

DYNAMIC_EXPRESSIONS = frozenset({
    "$sum", "$avg", "$min", "$max", "$first", "$last", "$push", "$addToSet",
    "$multiply", "$divide", "$subtract", "$add", "$round", "$cond", "$ifNull",
    "$eq", "$ne", "$gt", "$gte", "$lt", "$lte", "$and", "$or", "$not", "$in",
    "$size", "$arrayElemAt", "$concat", "$toLower", "$toUpper", "$year", "$month",
    "$dayOfMonth", "$dateToString", "$literal",
})


def _dynamic_collection_name(name: Any) -> str:
    if not isinstance(name, str) or name not in DYNAMIC_COLLECTIONS:
        raise ValueError("Coleccion no permitida en consulta dinamica")
    return os.getenv(DYNAMIC_COLLECTIONS[name], name)


def _validate_expression(value: Any, depth: int = 0) -> None:
    if depth > 30:
        raise ValueError("Consulta dinamica demasiado anidada")
    if isinstance(value, dict):
        for key, item in value.items():
            if "\x00" in key or (key.startswith("$") and key not in DYNAMIC_EXPRESSIONS):
                raise ValueError(f"Operador de expresion no permitido: {key}")
            _validate_expression(item, depth + 1)
    elif isinstance(value, list):
        for item in value:
            _validate_expression(item, depth + 1)
    elif isinstance(value, int) and not isinstance(value, bool):
        _validate_integer(value, -(2**63), 2**63 - 1, "query integer")
    elif isinstance(value, float) and not math.isfinite(value):
        raise ValueError("Query numbers must be finite")


def _validate_sort(value: Any) -> None:
    if not isinstance(value, dict) or not value:
        raise ValueError("orden debe ser un objeto no vacio")
    for field, direction in value.items():
        if not field or field.startswith("$") or "\x00" in field:
            raise ValueError("Campo de orden no valido")
        if type(direction) is not int or direction not in (-1, 1):
            raise ValueError("La direccion de orden debe ser 1 o -1")


def _validate_pipeline(pipeline: Any, depth: int = 0) -> None:
    if depth > 10 or not isinstance(pipeline, list) or len(pipeline) > 30:
        raise ValueError("pipeline debe ser una lista de hasta 30 etapas")
    for stage in pipeline:
        if not isinstance(stage, dict) or len(stage) != 1:
            raise ValueError("Cada etapa debe tener exactamente un operador")
        operator, value = next(iter(stage.items()))
        if operator == "$match":
            if not isinstance(value, dict):
                raise ValueError("$match debe ser un objeto")
            _validate_filter(value, None)
        elif operator == "$sort":
            _validate_sort(value)
        elif operator in {"$limit", "$skip"}:
            _validate_integer(value, 1 if operator == "$limit" else 0, 2**31 - 1, operator)
        elif operator == "$lookup":
            if not isinstance(value, dict) or set(value) != {"from", "localField", "foreignField", "as"}:
                raise ValueError("$lookup solo admite from, localField, foreignField y as")
            physical_name = _dynamic_collection_name(value["from"])
            for field in ("localField", "foreignField", "as"):
                if not isinstance(value[field], str) or not value[field] or value[field].startswith("$") or "\x00" in value[field]:
                    raise ValueError("Campo de $lookup no valido")
            value["from"] = physical_name
        elif operator == "$facet":
            if not isinstance(value, dict) or not value:
                raise ValueError("$facet debe ser un objeto no vacio")
            for name, nested in value.items():
                if not name or name.startswith("$") or "\x00" in name:
                    raise ValueError("Nombre de facet no valido")
                _validate_pipeline(nested, depth + 1)
        elif operator in {"$group", "$project", "$addFields", "$set", "$replaceRoot"}:
            if not isinstance(value, dict):
                raise ValueError(f"{operator} debe ser un objeto")
            _validate_expression(value)
        elif operator in {"$unwind", "$count", "$unset", "$replaceWith"}:
            _validate_expression(value)
        else:
            # Lista cerrada: tambien rechaza $out/$merge en pipelines anidados.
            raise ValueError(f"Etapa de agregacion no permitida: {operator}")


def _validate_integer(value: Any, minimum: int, maximum: int, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} must be an integer")
    if not minimum <= value <= maximum:
        raise ValueError(f"{name} is out of range")
    return value


def _validate_value(value: Any) -> None:
    if isinstance(value, int) and not isinstance(value, bool):
        _validate_integer(value, -(2**63), 2**63 - 1, "query integer")
    elif isinstance(value, float) and not math.isfinite(value):
        raise ValueError("Query numbers must be finite")
    elif isinstance(value, list):
        for item in value:
            _validate_value(item)
    elif isinstance(value, dict):
        for key, item in value.items():
            if key.startswith("$") or "\x00" in key:
                raise ValueError("Operators are not allowed in literal values")
            _validate_value(item)


def _validate_condition(condition: dict[str, Any]) -> None:
    for operator, value in condition.items():
        if operator in {"$eq", "$ne", "$gt", "$gte", "$lt", "$lte"}:
            _validate_value(value)
        elif operator in {"$in", "$nin"}:
            if not isinstance(value, list):
                raise ValueError(f"{operator} requires a list of values")
            _validate_value(value)
        elif operator == "$exists":
            if not isinstance(value, bool):
                raise ValueError("$exists requires a boolean")
        elif operator == "$not":
            if not isinstance(value, dict) or not value:
                raise ValueError("$not requires an operator object")
            _validate_condition(value)
        else:
            raise ValueError(f"Unsupported query operator: {operator}")


def _validate_filter(query: dict[str, Any], allowed_fields: frozenset[str] | None) -> None:
    for field, value in query.items():
        if field in {"$and", "$or", "$nor"}:
            if not isinstance(value, list) or not value:
                raise ValueError(f"{field} requires a nonempty list of objects")
            for item in value:
                if not isinstance(item, dict):
                    raise ValueError(f"{field} requires a list of objects")
                _validate_filter(item, allowed_fields)
        elif field.startswith("$"):
            raise ValueError(f"Unsupported query operator: {field}")
        else:
            if not field or "\x00" in field or (
                allowed_fields is not None and field not in allowed_fields
            ):
                raise ValueError(f"Unsupported query field: {field}")
            if isinstance(value, dict) and any(key.startswith("$") for key in value):
                _validate_condition(value)
            else:
                _validate_value(value)


class MongoRepository(Repository):
    """Generic MongoDB repository backed by a named collection."""

    def __init__(
        self,
        collection_name: str,
        database_name: str | None = None,
        mongo_uri: str | None = None,
        client: MongoClient[Any] | None = None,
    ) -> None:
        if not collection_name.strip():
            raise ValueError("collection_name must not be empty")

        self._client = client if client is not None else MongoClient(
            mongo_uri or os.getenv("MONGO_URI", "mongodb://localhost:27017"),
            serverSelectionTimeoutMS=int(os.getenv("MONGO_SERVER_SELECTION_TIMEOUT_MS", "5000")),
            socketTimeoutMS=int(os.getenv("MONGO_SOCKET_TIMEOUT_MS", "10000")),
            tz_aware=True,
        )
        database = database_name or os.getenv("MONGO_DATABASE", "TransMasivo")
        self.collection: Collection[Any] = self._client[database][collection_name].with_options(
            codec_options=CodecOptions(tz_aware=True, tzinfo=timezone.utc)
        )

    @staticmethod
    def _normalize_id(entity_id: Any) -> int:
        return _validate_integer(entity_id, -(2**63), 2**63 - 1, "_id")

    def _find(self, query: dict[str, Any], limit: int, offset: int) -> list[dict[str, Any]]:
        _validate_integer(limit, 1, 1000, "limit")
        _validate_integer(offset, 0, 2**31 - 1, "offset")
        return list(
            self.collection.find(query).sort("_id", 1).skip(offset).limit(limit)
            .max_time_ms(int(os.getenv("MONGO_QUERY_TIMEOUT_MS", "5000")))
        )

    def findAll(self, limit: int = 100, offset: int = 0) -> list[dict[str, Any]]:
        return self._find({}, limit, offset)

    def findById(self, entity_id: Any) -> dict[str, Any] | None:
        return self.collection.find_one({"_id": self._normalize_id(entity_id)})

    def create(self, entity: Mapping[str, Any]) -> dict[str, Any]:
        document = dict(entity)
        document["_id"] = self._normalize_id(document.get("_id"))
        self.collection.insert_one(document)
        return document

    def update(self, entity_id: Any, entity: Mapping[str, Any]) -> dict[str, Any] | None:
        document = dict(entity)
        document["_id"] = self._normalize_id(entity_id)
        result = self.collection.replace_one(
            {"_id": document["_id"]}, document, upsert=False
        )
        return document if result.matched_count else None

    def save(self, entity: Mapping[str, Any]) -> dict[str, Any]:
        document = dict(entity)
        document["_id"] = self._normalize_id(document.get("_id"))
        self.collection.replace_one(
            {"_id": document["_id"]}, document, upsert=True,
        )

        if isinstance(entity, MutableMapping):
            entity.clear()
            entity.update(document)

        return document

    def delete(self, entity_id: Any) -> bool:
        result = self.collection.delete_one({"_id": self._normalize_id(entity_id)})
        return result.deleted_count > 0

    def query(
        self, query: str, limit: int = 100, offset: int = 0, *,
        allowed_fields: frozenset[str] | None = None,
        dinamica: bool = False,
    ) -> list[dict[str, Any]]:
        if not isinstance(query, str):
            raise ValueError("MongoDB query must be a JSON string")
        try:
            filter_query = json.loads(query)
        except json.JSONDecodeError as error:
            raise ValueError("MongoDB query must be valid JSON") from error

        if not isinstance(filter_query, dict):
            raise ValueError("MongoDB query must be a JSON object")

        if dinamica:
            return self._query_dinamica(filter_query, limit, offset)
        _validate_filter(filter_query, allowed_fields)
        return self._find(filter_query, limit, offset)

    def _query_dinamica(
        self, query: dict[str, Any], limit: int, offset: int,
    ) -> list[dict[str, Any]]:
        _validate_integer(limit, 1, 1000, "limit")
        _validate_integer(offset, 0, 2**31 - 1, "offset")
        # Limite obligatorio: nunca devolver mas de 100 documentos dinamicos,
        # incluso si Gemini pide un limite superior o un pipeline sin $limit.
        requested_limit = query.get("limite", 100)
        _validate_integer(requested_limit, 1, 2**31 - 1, "limite")
        bounded_limit = min(limit, requested_limit, 100)
        operation = query.get("operacion")
        if operation == "find":
            allowed = {"coleccion", "operacion", "filtro", "proyeccion", "orden", "limite"}
        elif operation == "aggregate":
            allowed = {"coleccion", "operacion", "pipeline", "limite"}
        else:
            raise ValueError("Solo se permiten las operaciones find y aggregate")
        if set(query) - allowed:
            raise ValueError("Parametros de consulta dinamica no permitidos")
        collection_name = _dynamic_collection_name(query.get("coleccion"))
        # Extended JSON permite fechas BSON sin ejecutar codigo generado.
        try:
            decoded = json_util.loads(json.dumps(query), json_options=json_util.RELAXED_JSON_OPTIONS)
        except (ValueError, TypeError, OverflowError, KeyError):
            raise ValueError("Extended JSON no valido") from None
        timeout = int(os.getenv("MONGO_QUERY_TIMEOUT_MS", "5000"))
        if operation == "find":
            expression = decoded.get("filtro", {})
            if not isinstance(expression, dict):
                raise ValueError("filtro debe ser un objeto")
            _validate_filter(expression, None)
            projection = decoded.get("proyeccion")
            if projection is not None:
                if not isinstance(projection, dict):
                    raise ValueError("proyeccion debe ser un objeto")
                _validate_expression(projection)
            order = decoded.get("orden", {"_id": 1})
            _validate_sort(order)
        else:
            pipeline = decoded.get("pipeline")
            _validate_pipeline(pipeline)

        # No cambiar self.collection: las 12 tools comparten este repositorio.
        collection = self.collection.database[collection_name].with_options(
            codec_options=CodecOptions(tz_aware=True, tzinfo=timezone.utc)
        )
        if operation == "find":
            cursor = (collection.find(expression, projection).sort(list(order.items()))
                      .skip(offset).limit(bounded_limit).max_time_ms(timeout))
        else:
            if offset:
                pipeline.append({"$skip": offset})
            pipeline.append({"$limit": bounded_limit})
            cursor = collection.aggregate(pipeline, maxTimeMS=timeout, allowDiskUse=False)
        # JSON generico: BSON Date/ObjectId/Decimal128/Binary usan Extended JSON.
        # Los DTOs nunca reciben objetos BSON que FastMCP no pueda serializar.
        with cursor:
            return json.loads(json_util.dumps(list(cursor), json_options=json_util.RELAXED_JSON_OPTIONS))
