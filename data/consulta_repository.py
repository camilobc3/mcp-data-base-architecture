import os
from typing import Any

from pymongo import MongoClient

from .mongo_repository import MongoRepository


class ConsultaRepository(MongoRepository):
    def __init__(
        self,
        database_name: str | None = None,
        mongo_uri: str | None = None,
        client: MongoClient[Any] | None = None,
    ) -> None:
        super().__init__(
            collection_name=os.getenv("MONGO_CONSULTAS_COLLECTION", "consultas"),
            database_name=database_name,
            mongo_uri=mongo_uri,
            client=client,
        )

    def findByCaseCode(self, case_code: str) -> dict[str, Any] | None:
        return self.collection.find_one({"caso_prueba.codigo": case_code})
