import os
import json
import math
from collections.abc import Mapping, MutableMapping
from datetime import timezone
from typing import Any

from bson.codec_options import CodecOptions
from pymongo import MongoClient
from pymongo.collection import Collection

from .repository import Repository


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
    ) -> list[dict[str, Any]]:
        if not isinstance(query, str):
            raise ValueError("MongoDB query must be a JSON string")
        try:
            filter_query = json.loads(query)
        except json.JSONDecodeError as error:
            raise ValueError("MongoDB query must be valid JSON") from error

        if not isinstance(filter_query, dict):
            raise ValueError("MongoDB query must be a JSON object")

        _validate_filter(filter_query, allowed_fields)
        return self._find(filter_query, limit, offset)
