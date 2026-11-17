import os
import unittest
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier, Lock
from unittest.mock import MagicMock, patch

from bson.int64 import Int64
from pymongo import DESCENDING, ReturnDocument
from pymongo.errors import DuplicateKeyError, OperationFailure

from business.contador_service import ContadorService
from data.contador_repository import ContadorRepository


class ContadorRepositoryTest(unittest.TestCase):
    def setUp(self):
        self.client = MagicMock()
        self.database = self.client["TransMasivo"]
        self.contadores = MagicMock()
        self.contadores.with_options.return_value = self.contadores
        self.usuarios = MagicMock()
        self.database.__getitem__.side_effect = lambda name: (
            self.contadores if name == "Contadores" else self.usuarios
        )
        self.repository = ContadorRepository(database_name="TransMasivo", client=self.client)
        self.contadores.find_one.return_value = None

    def test_initializes_from_highest_integer_id_and_increments_atomically(self):
        self.usuarios.find_one.return_value = {"_id": 100}
        self.contadores.find_one_and_update.return_value = {"_id": "Usuarios", "ultimo_id": 101}

        self.assertEqual(self.repository.obtenerSiguienteId("Usuarios"), 101)

        self.usuarios.find_one.assert_called_once_with(
            {"_id": {"$type": ["int", "long"]}},
            projection={"_id": 1},
            sort=[("_id", DESCENDING)],
        )
        self.contadores.update_one.assert_called_once_with(
            {"_id": "Usuarios"}, {"$max": {"ultimo_id": 100}}, upsert=True
        )
        self.contadores.find_one_and_update.assert_called_once_with(
            {"_id": "Usuarios"},
            {"$inc": {"ultimo_id": 1}},
            return_document=ReturnDocument.AFTER,
            upsert=True,
        )

    def test_empty_collection_starts_at_one(self):
        self.usuarios.find_one.return_value = None
        self.contadores.find_one_and_update.return_value = {"ultimo_id": 1}

        self.assertEqual(self.repository.obtenerSiguienteId("Usuarios"), 1)
        self.contadores.update_one.assert_called_once_with(
            {"_id": "Usuarios"}, {"$max": {"ultimo_id": 0}}, upsert=True
        )

    def test_existing_counter_is_not_reinitialized(self):
        self.contadores.find_one.return_value = {"_id": "Usuarios"}
        self.contadores.find_one_and_update.side_effect = [
            {"ultimo_id": 101}, {"ultimo_id": 102}
        ]

        self.assertEqual(self.repository.obtenerSiguienteId("Usuarios"), 101)
        self.assertEqual(self.repository.obtenerSiguienteId("Usuarios"), 102)
        self.usuarios.find_one.assert_not_called()
        self.contadores.update_one.assert_not_called()

    def test_concurrent_initialization_duplicate_retries_without_upsert(self):
        self.usuarios.find_one.return_value = {"_id": 100}
        self.contadores.update_one.side_effect = [DuplicateKeyError("duplicate counter"), None]
        self.contadores.find_one_and_update.return_value = {"ultimo_id": 102}

        self.assertEqual(self.repository.obtenerSiguienteId("Usuarios"), 102)
        self.assertEqual(self.contadores.update_one.call_count, 2)
        self.contadores.update_one.assert_called_with(
            {"_id": "Usuarios"}, {"$max": {"ultimo_id": 100}}, upsert=False
        )

    def test_parallel_initialization_and_independent_sequences(self):
        workers = 8
        barrier = Barrier(workers)
        lock = Lock()
        counters = {}
        self.usuarios.find_one.return_value = {"_id": 100}

        def find_counter(query, **kwargs):
            with lock:
                exists = query["_id"] in counters
            if query["_id"] == "Usuarios" and not exists:
                barrier.wait(timeout=10)
            return {"_id": query["_id"]} if exists else None

        def initialize(query, update, **kwargs):
            with lock:
                name = query["_id"]
                base = update["$max"]["ultimo_id"]
                counters[name] = max(counters.get(name, base), base)

        def increment(query, update, **kwargs):
            with lock:
                name = query["_id"]
                counters[name] += update["$inc"]["ultimo_id"]
                return {"_id": name, "ultimo_id": counters[name]}

        self.contadores.find_one.side_effect = find_counter
        self.contadores.update_one.side_effect = initialize
        self.contadores.find_one_and_update.side_effect = increment

        with ThreadPoolExecutor(max_workers=workers) as executor:
            ids = list(executor.map(lambda _: self.repository.obtenerSiguienteId("Usuarios"), range(workers)))

        self.assertEqual(sorted(ids), list(range(101, 101 + workers)))
        self.assertEqual(self.repository.obtenerSiguienteId("Tarjetas"), 101)
        self.assertEqual(self.repository.obtenerSiguienteId("Usuarios"), 101 + workers)
        self.assertEqual(self.repository.obtenerSiguienteId("Tarjetas"), 102)

    def test_bson_long_is_supported(self):
        self.contadores.find_one.return_value = {"_id": "Usuarios"}
        self.contadores.find_one_and_update.return_value = {"ultimo_id": Int64(2**40)}
        self.assertEqual(self.repository.obtenerSiguienteId("Usuarios"), 2**40)

    def test_invalid_names_do_not_access_mongo(self):
        for name in ("", " ", "\t"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.repository.obtenerSiguienteId(name)
        self.contadores.find_one.assert_not_called()
        self.contadores.find_one_and_update.assert_not_called()

    def test_errors_do_not_produce_fallback_ids(self):
        self.contadores.find_one.return_value = {"_id": "Usuarios"}
        self.contadores.find_one_and_update.side_effect = OperationFailure("Mongo unavailable")
        with self.assertRaises(OperationFailure):
            self.repository.obtenerSiguienteId("Usuarios")

    def test_non_duplicate_initialization_failure_is_propagated(self):
        self.usuarios.find_one.return_value = None
        self.contadores.update_one.side_effect = OperationFailure("not authorized")
        with self.assertRaises(OperationFailure):
            self.repository.obtenerSiguienteId("Usuarios")
        self.contadores.find_one_and_update.assert_not_called()

    def test_invalid_counter_results_are_rejected(self):
        self.contadores.find_one.return_value = {"_id": "Usuarios"}
        for value in (1.5, True, "101"):
            with self.subTest(value=value), self.assertRaises(TypeError):
                self.contadores.find_one_and_update.return_value = {"ultimo_id": value}
                self.repository.obtenerSiguienteId("Usuarios")
        self.contadores.find_one_and_update.return_value = None
        with self.assertRaises(RuntimeError):
            self.repository.obtenerSiguienteId("Usuarios")

    def test_default_connection_uses_environment(self):
        with patch.dict(os.environ, {"MONGO_URI": "mongodb://example:27017", "MONGO_DATABASE": "Example"}):
            with patch("data.contador_repository.MongoClient") as factory:
                repository = ContadorRepository()
                factory.assert_called_once_with(
                    "mongodb://example:27017",
                    serverSelectionTimeoutMS=5000,
                    socketTimeoutMS=10000,
                    tz_aware=True,
                )
                self.assertIs(repository.collection, factory.return_value["Example"]["Contadores"].with_options.return_value)


class ContadorServiceTest(unittest.TestCase):
    def test_delegates_to_injected_repository(self):
        repository = MagicMock(spec=ContadorRepository)
        repository.obtenerSiguienteId.return_value = 101
        service = ContadorService(repository=repository)
        self.assertEqual(service.obtenerSiguienteId("Usuarios"), 101)
        repository.obtenerSiguienteId.assert_called_once_with("Usuarios")

    def test_creates_default_repository(self):
        with patch("business.contador_service.ContadorRepository") as factory:
            service = ContadorService()
            self.assertIs(service.repository, factory.return_value)
            factory.assert_called_once_with()

    def test_repository_errors_are_propagated(self):
        repository = MagicMock(spec=ContadorRepository)
        repository.obtenerSiguienteId.side_effect = OperationFailure("Mongo unavailable")
        with self.assertRaises(OperationFailure):
            ContadorService(repository).obtenerSiguienteId("Usuarios")


if __name__ == "__main__":
    unittest.main()
