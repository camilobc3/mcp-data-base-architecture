import os
from typing import Any

from pymongo import MongoClient

from .mongo_repository import MongoRepository


class EvaluacionRepository(MongoRepository):
    def __init__(
        self,
        database_name: str | None = None,
        mongo_uri: str | None = None,
        client: MongoClient[Any] | None = None,
    ) -> None:
        super().__init__(
            collection_name=os.getenv("MONGO_EVALUACIONES_COLLECTION", "evaluaciones"),
            database_name=database_name,
            mongo_uri=mongo_uri,
            client=client,
        )

    def findByRun(
        self,
        *,
        consulta_id: int,
        estrategia_chunking: str | None,
        run_id: str,
        tipo_busqueda: str,
    ) -> dict[str, Any] | None:
        return self.collection.find_one({
            "consulta_id": consulta_id,
            "estrategia_chunking": estrategia_chunking,
            "run_id": run_id,
            "tipo_busqueda": tipo_busqueda,
        })
