import os
from typing import Any

from pymongo import MongoClient

from .mongo_repository import MongoRepository


class MantenimientoRepository(MongoRepository):
    """Mantenimiento repository implemented exclusively with MongoDB."""

    def __init__(
        self,
        database_name: str | None = None,
        mongo_uri: str | None = None,
        client: MongoClient[Any] | None = None,
    ) -> None:
        super().__init__(
            collection_name=os.getenv(
                "MONGO_MANTENIMIENTOS_COLLECTION",
                "mantenimientos",
            ),
            database_name=database_name,
            mongo_uri=mongo_uri,
            client=client,
        )
