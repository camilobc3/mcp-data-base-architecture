import json
import os
import unittest
from dataclasses import dataclass
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from bson import BSON, ObjectId
from bson.int64 import Int64
from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError

from data.contador_repository import ContadorRepository
from data.entity_document import from_document, to_document
from data.mongo_repository import MongoRepository
from data.usuario_repository import UsuarioRepository


@dataclass
class DocumentEntity:
    _id: int
    fecha_registro: datetime


@dataclass
class PlainEntity:
    id: int


class RepositoryContractsTest(unittest.TestCase):
    def setUp(self):
        self.client = MagicMock()
        self.raw_collection = self.client["TransMasivo"]["usuarios"]
        self.repository = UsuarioRepository(client=self.client)
        self.collection = self.repository.collection
        self.cursor = MagicMock()
        self.collection.find.return_value = self.cursor
        for method in ("sort", "skip", "limit", "max_time_ms"):
            getattr(self.cursor, method).return_value = self.cursor
        self.cursor.__iter__.return_value = iter([{"_id": 1}])

    def test_default_and_explicit_pagination_share_bounded_sorted_cursor(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(self.repository.findAll(), [{"_id": 1}])
        self.collection.find.assert_called_once_with({})
        self.cursor.sort.assert_called_once_with("_id", 1)
        self.cursor.skip.assert_called_once_with(0)
        self.cursor.limit.assert_called_once_with(100)
        self.cursor.max_time_ms.assert_called_once_with(5000)
        with patch.dict(os.environ, {"MONGO_QUERY_TIMEOUT_MS": "1234"}):
            self.repository.query('{"nombre": "Ana"}', 1000, 2**31 - 1)
        self.collection.find.assert_called_with({"nombre": "Ana"})
        self.cursor.skip.assert_called_with(2**31 - 1)
        self.cursor.limit.assert_called_with(1000)
        self.cursor.max_time_ms.assert_called_with(1234)

    def test_invalid_pagination_never_accesses_mongo(self):
        for method in (self.repository.findAll, lambda **kw: self.repository.query("{}", **kw)):
            for limit in (True, False, 0, -1, 1001, 1.0, "10", None):
                with self.subTest(limit=limit), self.assertRaises(ValueError):
                    method(limit=limit)
            for offset in (True, False, -1, 2**31, 1.0, "0", None):
                with self.subTest(offset=offset), self.assertRaises(ValueError):
                    method(offset=offset)
        self.collection.find.assert_not_called()

    def test_supported_query_operators(self):
        filters = [
            {"_id": {op: 1}} for op in ("$eq", "$ne", "$gt", "$gte", "$lt", "$lte")
        ] + [
            {"_id": {"$in": [1, 2**63 - 1, -(2**63)]}},
            {"nombre": {"$nin": ["Ana", None]}},
            {"email": {"$exists": False}},
            {"_id": {"$not": {"$gte": 10}}},
        ]
        for op in ("$and", "$or", "$nor"):
            filters.append({op: [{"_id": 1}, {"nombre": "Ana"}]})
        for query in filters:
            with self.subTest(query=query):
                self.repository.query(json.dumps(query))
                self.collection.find.assert_called_with(query)

    def test_unsafe_or_malformed_queries_are_rejected_before_mongo(self):
        queries = [
            "[]", "null", "1", "not json", None, {},
            '{"_id": NaN}', '{"_id": Infinity}', '{"_id": -Infinity}',
            '{"_id": 1e999}',
        ]
        filters = [
            {op: "code"} for op in ("$where", "$function", "$expr", "$regex", "$unknown")
        ] + [
            {"nombre": {op: "code"}} for op in ("$where", "$function", "$expr", "$regex")
        ] + [
            {"$and": {}}, {"$or": []}, {"$nor": [1]},
            {"nombre": {"$exists": 1}}, {"nombre": {"$in": "Ana"}},
            {"nombre": {"$nin": {}}}, {"nombre": {"$not": 1}},
            {"nombre": {"$not": {}}}, {"nombre": {"$not": {"$regex": "x"}}},
            {"nombre": {"$eq": {"$where": "code"}}},
            {"nombre": {"$in": [{"$regex": "x"}]}},
            {"_id": 2**63}, {"_id": -(2**63) - 1},
            {"$and": [{"password": "secret"}]}, {"nombre.x": "Ana"},
            {"": 1}, {"nombre\x00": 1},
        ]
        for query in queries + [json.dumps(value) for value in filters]:
            with self.subTest(query=query), self.assertRaises(ValueError):
                self.repository.query(query)
        self.collection.find.assert_not_called()

    def test_usuario_allowlist_cannot_be_widened_but_can_be_narrowed(self):
        for field in ("_id", "tipo_documento", "documento", "nombre", "email", "telefono", "fecha_registro"):
            self.repository.query(json.dumps({field: {"$exists": True}}))
        with self.assertRaises(ValueError):
            self.repository.query('{"password": 1}', allowed_fields=frozenset({"password"}))
        with self.assertRaises(ValueError):
            self.repository.query('{"nombre": "Ana"}', allowed_fields=frozenset({"email"}))
        self.repository.query('{"email": "a@b.c"}', allowed_fields=frozenset({"email"}))

    def test_generic_repository_optional_allowlist(self):
        repository = MongoRepository("usuarios", client=self.client)
        repository.query('{"custom": 1}')
        with self.assertRaises(ValueError):
            repository.query('{"custom": 1}', allowed_fields=frozenset({"_id"}))

    def test_invalid_ids_never_access_mongo(self):
        for value in (None, True, False, 1.0, "1", "0123456789abcdef01234567", ObjectId(), 2**63, -(2**63) - 1):
            for action in (
                lambda: self.repository.findById(value),
                lambda: self.repository.update(value, {"nombre": "Ana"}),
                lambda: self.repository.delete(value),
                lambda: self.repository.create({"_id": value}),
                lambda: self.repository.save({"_id": value}),
            ):
                with self.subTest(value=value), self.assertRaises(ValueError):
                    action()
        for action in (self.repository.create, self.repository.save):
            with self.assertRaises(ValueError):
                action({"nombre": "Ana"})
        self.assertEqual(self.collection.mock_calls, [])

    def test_canonical_ids_crud_insert_only_and_save_mutation(self):
        self.collection.replace_one.return_value = SimpleNamespace(matched_count=1)
        self.collection.delete_one.return_value = SimpleNamespace(deleted_count=1)
        for value in (-(2**63), 0, 2**63 - 1, Int64(2**40)):
            document = {"_id": value, "nombre": "Ana"}
            self.assertEqual(self.repository.create(document), document)
            self.collection.insert_one.assert_called_with(document)
            self.repository.findById(value)
            self.collection.find_one.assert_called_with({"_id": value})
            self.assertEqual(self.repository.update(value, {"_id": 99, "nombre": "Ana"}), document)
            self.collection.replace_one.assert_called_with({"_id": value}, document, upsert=False)
            self.repository.delete(value)
            self.collection.delete_one.assert_called_with({"_id": value})
            self.assertEqual(self.repository.save(document), document)
            self.collection.replace_one.assert_called_with({"_id": value}, document, upsert=True)
        self.collection.replace_one.reset_mock()
        self.collection.insert_one.side_effect = DuplicateKeyError("duplicate")
        with self.assertRaises(DuplicateKeyError):
            self.repository.create({"_id": 1})
        self.collection.replace_one.assert_not_called()

    def test_utc_bson_roundtrip_and_plain_mapping(self):
        options = self.raw_collection.with_options.call_args.kwargs["codec_options"]
        instant = datetime(2026, 11, 16, 12, 30, tzinfo=timezone.utc)
        decoded = BSON(BSON.encode({"_id": 1, "fecha_registro": instant})).decode(codec_options=options)
        self.assertIs(decoded["fecha_registro"].tzinfo, timezone.utc)
        entity = from_document(DocumentEntity, decoded)
        self.assertEqual(to_document(entity), decoded)
        self.assertEqual(to_document(PlainEntity(7)), {"id": 7})
        self.assertEqual(from_document(PlainEntity, {"id": 7, "_id": 99}), PlainEntity(7))
        self.assertIs(self.repository._client, self.client)


class ConnectionAndCounterContractsTest(unittest.TestCase):
    def test_connection_defaults_and_environment_are_consistent(self):
        for module, repository_type, collection in (
            ("data.mongo_repository", MongoRepository, "usuarios"),
            ("data.contador_repository", ContadorRepository, "Contadores"),
        ):
            for environment, database, selection, socket in (
                ({}, "TransMasivo", 5000, 10000),
                ({"MONGO_DATABASE": "Custom", "MONGO_URI": "mongodb://example:27017",
                  "MONGO_SERVER_SELECTION_TIMEOUT_MS": "123", "MONGO_SOCKET_TIMEOUT_MS": "456"},
                 "Custom", 123, 456),
            ):
                with self.subTest(module=module, environment=environment):
                    with patch.dict(os.environ, environment, clear=True), patch(f"{module}.MongoClient") as factory:
                        repository = repository_type("usuarios") if repository_type is MongoRepository else repository_type()
                    factory.assert_called_once_with(
                        environment.get("MONGO_URI", "mongodb://localhost:27017"),
                        serverSelectionTimeoutMS=selection, socketTimeoutMS=socket, tz_aware=True,
                    )
                    raw = factory.return_value[database][collection]
                    self.assertIs(repository.collection, raw.with_options.return_value)
                    options = raw.with_options.call_args.kwargs["codec_options"]
                    self.assertTrue(options.tz_aware)
                    self.assertIs(options.tzinfo, timezone.utc)

    def test_injected_counter_increments_without_resetting(self):
        client = MagicMock()
        with patch("data.contador_repository.MongoClient") as factory:
            repository = ContadorRepository(client=client)
        factory.assert_not_called()
        self.assertIs(repository._client, client)
        collection = repository.collection
        collection.find_one.return_value = {"_id": "usuarios", "ultimo_id": 100}
        collection.find_one_and_update.side_effect = [{"ultimo_id": 101}, {"ultimo_id": 102}]
        self.assertEqual(repository.obtenerSiguienteId("usuarios"), 101)
        self.assertEqual(repository.obtenerSiguienteId("usuarios"), 102)
        collection.update_one.assert_not_called()
        client["TransMasivo"]["usuarios"].find_one.assert_not_called()
        self.assertEqual(collection.find_one_and_update.call_count, 2)
        collection.find_one_and_update.assert_called_with(
            {"_id": "usuarios"}, {"$inc": {"ultimo_id": 1}},
            return_document=ReturnDocument.AFTER, upsert=True,
        )

    def test_counter_initialization_preserves_maximum_before_increment(self):
        client = MagicMock()
        repository = ContadorRepository(client=client)
        collection = repository.collection
        collection.find_one.return_value = None
        client["TransMasivo"]["usuarios"].find_one.return_value = {"_id": 100}
        collection.find_one_and_update.return_value = {"ultimo_id": 101}
        self.assertEqual(repository.obtenerSiguienteId("usuarios"), 101)
        collection.update_one.assert_called_once_with(
            {"_id": "usuarios"}, {"$max": {"ultimo_id": 100}}, upsert=True,
        )


if __name__ == "__main__":
    unittest.main()
