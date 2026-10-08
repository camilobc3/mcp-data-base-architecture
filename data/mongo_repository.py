import os
import json
from collections.abc import Mapping, MutableMapping
from typing import Any

from bson import ObjectId
from pymongo import MongoClient
from pymongo.collection import Collection

from .repository import Repository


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

        self._client = client or MongoClient(
            mongo_uri or os.getenv("MONGO_URI", "mongodb://localhost:27017")
        )
        database = database_name or os.getenv("MONGO_DATABASE", "students")
        self.collection: Collection[Any] = self._client[database][collection_name]

    @staticmethod
    def _normalize_id(entity_id: Any) -> Any:
        if isinstance(entity_id, str) and ObjectId.is_valid(entity_id):
            return ObjectId(entity_id)
        return entity_id

    def findAll(self) -> list[dict[str, Any]]:
        return list(self.collection.find({}))

    def findById(self, entity_id: Any) -> dict[str, Any] | None:
        return self.collection.find_one({"_id": self._normalize_id(entity_id)})

    def save(self, entity: Mapping[str, Any]) -> dict[str, Any]:
        document = dict(entity)
        entity_id = document.get("_id")

        if entity_id is None:
            result = self.collection.insert_one(document)
            document["_id"] = result.inserted_id
        else:
            document["_id"] = self._normalize_id(entity_id)
            self.collection.replace_one(
                {"_id": document["_id"]},
                document,
                upsert=True,
            )

        if isinstance(entity, MutableMapping):
            entity.clear()
            entity.update(document)

        return document

    def delete(self, entity_id: Any) -> bool:
        result = self.collection.delete_one({"_id": self._normalize_id(entity_id)})
        return result.deleted_count > 0

    def query(self, query: str) -> list[dict[str, Any]]:
        try:
            filter_query = json.loads(query)
        except json.JSONDecodeError as error:
            raise ValueError("MongoDB query must be valid JSON") from error

        if not isinstance(filter_query, dict):
            raise ValueError("MongoDB query must be a JSON object")

        return list(self.collection.find(filter_query))
