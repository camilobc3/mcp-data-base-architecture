import os
from typing import Any

from pymongo import MongoClient

from .mongo_repository import MongoRepository


class UsuarioRepository(MongoRepository):
    """Repositorio de usuarios implementado exclusivamente con MongoDB."""

    def __init__(
        self,
        database_name: str | None = None,
        mongo_uri: str | None = None,
        client: MongoClient[Any] | None = None,
    ) -> None:
        super().__init__(
            collection_name=os.getenv("MONGO_USUARIOS_COLLECTION", "usuarios"),
            database_name=database_name,
            mongo_uri=mongo_uri,
            client=client,
        )

    def query(
        self, query: str, limit: int = 100, offset: int = 0, *,
        allowed_fields: frozenset[str] | None = None,
        dinamica: bool = False,
    ) -> list[dict[str, Any]]:
        fields = frozenset({
            "_id", "tipo_documento", "documento", "nombre", "email", "telefono",
            "fecha_registro",
        })
        if allowed_fields is not None:
            fields = fields.intersection(allowed_fields)
        return super().query(query, limit, offset, allowed_fields=fields, dinamica=dinamica)
