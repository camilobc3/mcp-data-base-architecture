import os
from datetime import timezone
from typing import Any

from bson.codec_options import CodecOptions
from pymongo import DESCENDING, MongoClient, ReturnDocument
from pymongo.collection import Collection
from pymongo.database import Database
from pymongo.errors import DuplicateKeyError


class ContadorRepository:
    def __init__(
        self,
        database_name: str | None = None,
        mongo_uri: str | None = None,
        client: MongoClient[Any] | None = None,
    ) -> None:
        self._client = client if client is not None else MongoClient(
            mongo_uri or os.getenv("MONGO_URI", "mongodb://localhost:27017"),
            serverSelectionTimeoutMS=int(os.getenv("MONGO_SERVER_SELECTION_TIMEOUT_MS", "5000")),
            socketTimeoutMS=int(os.getenv("MONGO_SOCKET_TIMEOUT_MS", "10000")),
            tz_aware=True,
        )
        self._database: Database[Any] = self._client[
            database_name or os.getenv("MONGO_DATABASE", "TransMasivo")
        ]
        self.collection: Collection[Any] = self._database["Contadores"].with_options(
            codec_options=CodecOptions(tz_aware=True, tzinfo=timezone.utc)
        )

    def obtenerSiguienteId(self, nombre_coleccion: str) -> int:
        if not nombre_coleccion.strip():
            raise ValueError("El nombre de la coleccion no puede estar vacio")

        filtro = {"_id": nombre_coleccion}
        if self.collection.find_one(filtro, projection={"_id": 1}) is None:
            ultimo = self._database[nombre_coleccion].find_one(
                {"_id": {"$type": ["int", "long"]}},
                projection={"_id": 1},
                sort=[("_id", DESCENDING)],
            )
            inicializacion = {"$max": {"ultimo_id": ultimo["_id"] if ultimo else 0}}
            try:
                self.collection.update_one(filtro, inicializacion, upsert=True)
            except DuplicateKeyError:
                # Otra solicitud pudo crear el contador mientras se consultaba el maximo.
                self.collection.update_one(filtro, inicializacion, upsert=False)

        documento = self.collection.find_one_and_update(
            filtro,
            {"$inc": {"ultimo_id": 1}},
            return_document=ReturnDocument.AFTER,
            upsert=True,
        )
        if documento is None:
            raise RuntimeError("MongoDB no devolvio el contador actualizado")
        siguiente_id = documento["ultimo_id"]
        if not isinstance(siguiente_id, int) or isinstance(siguiente_id, bool):
            raise TypeError("El contador debe contener un ultimo_id entero")
        return siguiente_id
