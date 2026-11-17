import os
import unittest
from copy import deepcopy
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from pymongo.errors import DuplicateKeyError

from business._service_utils import contador_para, repositorio_relacionado
from data.entity_document import from_document, to_document
from data.mongo_repository import MongoRepository
from data.usuario_repository import UsuarioRepository
from models.entity.vehiculo_entity import VehiculoEntity
from test_dto_contracts import EXAMPLES, get_dto, load_example


class EntityDocumentTest(unittest.TestCase):
    def test_all_examples_round_trip_with_typed_nested_entities(self):
        for name, folder in EXAMPLES.items():
            examples = load_example(name)
            documents = examples if isinstance(examples, list) else [examples]
            module = __import__(f"models.entity.{folder}_entity", fromlist=["*"])
            entity_type = next(
                value for value in vars(module).values()
                if isinstance(value, type) and value.__module__ == module.__name__
            )
            for index, document in enumerate(documents):
                with self.subTest(entity=folder, index=index):
                    original = deepcopy(document)
                    entity = from_document(entity_type, document)
                    output = get_dto(folder, "salida").model_validate(entity)
                    self.assertEqual(output.model_dump(by_alias=True, exclude_none=True),
                                     get_dto(folder, "salida").model_validate(document).model_dump(by_alias=True, exclude_none=True))
                    self.assertEqual(from_document(entity_type, to_document(entity)), entity)
                    self.assertEqual(document, original)

    def test_missing_vehicle_identifier_is_not_invented(self):
        document = load_example("Vehiculos")[0]
        document.pop("placa_o_identificador")
        with self.assertRaises(ValueError):
            from_document(VehiculoEntity, document)


class MongoPersistenceTest(unittest.TestCase):
    def setUp(self):
        self.client = MagicMock()
        self.repository = MongoRepository("UsuariosPersonalizados", database_name="CustomDB", client=self.client)
        self.collection = self.repository.collection

    def test_create_only_inserts_and_does_not_replace_on_duplicate(self):
        document = {"_id": 7, "nombre": "Ana"}
        self.collection.insert_one.return_value = SimpleNamespace(inserted_id=7)
        self.assertEqual(self.repository.create(document), document)
        self.collection.insert_one.assert_called_once_with(document)
        self.collection.replace_one.assert_not_called()
        self.collection.insert_one.side_effect = DuplicateKeyError("duplicate id")
        with self.assertRaises(DuplicateKeyError):
            self.repository.create(document)
        self.collection.replace_one.assert_not_called()

    def test_update_replaces_without_upsert_and_preserves_argument_id(self):
        self.collection.replace_one.return_value = SimpleNamespace(matched_count=1)
        self.assertEqual(self.repository.update(7, {"_id": 99, "nombre": "Ana"}),
                         {"_id": 7, "nombre": "Ana"})
        self.collection.replace_one.assert_called_once_with(
            {"_id": 7}, {"_id": 7, "nombre": "Ana"}, upsert=False
        )
        self.collection.insert_one.assert_not_called()

    def test_update_does_not_recreate_deleted_resource(self):
        self.collection.replace_one.return_value = SimpleNamespace(matched_count=0)
        self.assertIsNone(self.repository.update(7, {"nombre": "Ana"}))
        self.collection.insert_one.assert_not_called()

    def test_related_repositories_and_counter_share_database_and_client(self):
        database = self.collection.database
        database.name = "CustomDB"
        related = repositorio_relacionado(self.repository, UsuarioRepository)
        counter = contador_para(self.repository)
        self.assertIs(related._client, database.client)
        self.assertIs(counter.repository._client, database.client)
        self.assertIs(counter.repository.collection,
                      database.client["CustomDB"]["Contadores"].with_options.return_value)

    def test_usuario_repository_uses_spanish_default_collection(self):
        with patch.dict(os.environ, {}, clear=True):
            repository = UsuarioRepository(database_name="TransMasivo", client=self.client)
        self.assertIs(repository.collection,
                      self.client["TransMasivo"]["usuarios"].with_options.return_value)
        self.assertEqual(type(repository).__name__, "UsuarioRepository")

    def test_usuario_repository_uses_spanish_collection_variable(self):
        with patch.dict(os.environ, {"MONGO_USUARIOS_COLLECTION": "Personas"}):
            repository = UsuarioRepository(database_name="TransMasivo", client=self.client)
        self.assertIs(repository.collection,
                      self.client["TransMasivo"]["Personas"].with_options.return_value)


if __name__ == "__main__":
    unittest.main()
