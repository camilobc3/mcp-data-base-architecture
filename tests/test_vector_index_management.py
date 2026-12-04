import unittest
from unittest.mock import MagicMock

from scripts.vectorial.gestionar_indices import (
    CHUNK_VECTOR_FIELDS,
    IMAGE_VECTOR_FIELDS,
    _ensure_search_index,
    _has_traditional_index,
    _text_index_status,
    _definition,
)


class VectorIndexManagementTest(unittest.TestCase):
    def test_definitions_use_actual_collection_paths_and_dimensions(self):
        chunk_vectors = [field for field in CHUNK_VECTOR_FIELDS if field["type"] == "vector"]
        chunk_filters = {field["path"] for field in CHUNK_VECTOR_FIELDS if field["type"] == "filter"}
        image_vectors = [field for field in IMAGE_VECTOR_FIELDS if field["type"] == "vector"]
        image_filters = {field["path"] for field in IMAGE_VECTOR_FIELDS if field["type"] == "filter"}

        self.assertEqual(chunk_vectors[0]["path"], "embedding")
        self.assertEqual(chunk_vectors[0]["numDimensions"], 384)
        self.assertIn("vehiculo_id", chunk_filters)
        self.assertNotIn("metadata.vehiculo_id", chunk_filters)
        self.assertEqual(
            {(field["path"], field["numDimensions"], field["similarity"]) for field in image_vectors},
            {
                ("embedding_imagen", 512, "cosine"),
                ("embedding_texto", 512, "cosine"),
            },
        )
        self.assertEqual(
            image_filters,
            {
                "metadata.vehiculo_id",
                "metadata.mantenimiento_id",
                "metadata.estacion_id",
                "metadata.tipo_dano",
            },
        )
    def test_missing_index_is_not_created_without_apply(self):
        collection = MagicMock()
        collection.list_search_indexes.return_value = iter([])

        status = _ensure_search_index(
            collection,
            "vector_index_vehiculos",
            _definition(CHUNK_VECTOR_FIELDS),
            apply=False,
            wait_seconds=0,
        )

        self.assertEqual(status, "MISSING")
        collection.create_search_index.assert_not_called()

    def test_apply_requests_creation_for_a_missing_search_index(self):
        collection = MagicMock()
        collection.list_search_indexes.return_value = iter([])

        status = _ensure_search_index(
            collection,
            "vector_index_vehiculos",
            _definition(CHUNK_VECTOR_FIELDS),
            apply=True,
            wait_seconds=0,
        )

        self.assertEqual(status, "MISSING")
        collection.create_search_index.assert_called_once_with(
            model={
                "name": "vector_index_vehiculos",
                "definition": _definition(CHUNK_VECTOR_FIELDS),
            }
        )

    def test_existing_ready_index_is_verified_without_recreation(self):
        definition = _definition(CHUNK_VECTOR_FIELDS)
        collection = MagicMock()
        collection.list_search_indexes.return_value = iter([{
            "name": "vector_index_vehiculos",
            "definition": definition,
            "status": "READY",
            "queryable": True,
        }])

        status = _ensure_search_index(
            collection,
            "vector_index_vehiculos",
            definition,
            apply=True,
            wait_seconds=0,
        )

        self.assertEqual(status, "READY")
        collection.create_search_index.assert_not_called()

    def test_equivalent_index_under_another_name_is_not_duplicated(self):
        definition = _definition(CHUNK_VECTOR_FIELDS)
        collection = MagicMock()
        collection.list_search_indexes.side_effect = lambda **kwargs: iter(
            [] if kwargs else [{
                "name": "manually_created_name",
                "definition": definition,
                "status": "READY",
            }]
        )

        status = _ensure_search_index(
            collection,
            "vector_index_vehiculos",
            definition,
            apply=True,
            wait_seconds=0,
        )

        self.assertEqual(status, "NAME_MISMATCH:manually_created_name")
        collection.create_search_index.assert_not_called()

    def test_text_index_checks_only_the_current_chunk_field(self):
        collection = MagicMock()
        collection.index_information.return_value = {"_id_": {"key": [("_id", 1)]}}
        self.assertEqual(_text_index_status(collection, apply=False), "MISSING")
        collection.create_index.assert_not_called()
        self.assertEqual(_text_index_status(collection, apply=True), "READY")
        collection.create_index.assert_called_once_with(
            [("contenido_chunk", "text")],
            name="contenido_chunk_text",
            default_language="spanish",
            language_override="language",
        )

        collection.index_information.return_value = {
            "contenido_chunk_text": {
                "key": [("_fts", "text"), ("_ftsx", 1)],
                "weights": {"contenido_chunk": 1},
                "default_language": "spanish",
            }
        }
        self.assertEqual(_text_index_status(collection, apply=False), "READY")

    def test_english_text_index_requires_explicit_spanish_rebuild(self):
        collection = MagicMock()
        collection.index_information.return_value = {
            "contenido_chunk_text": {
                "key": [("_fts", "text"), ("_ftsx", 1)],
                "weights": {"contenido_chunk": 1},
                "default_language": "english",
                "language_override": "language",
            }
        }

        self.assertEqual(
            _text_index_status(collection, apply=False),
            "LANGUAGE_MISMATCH:english",
        )
        collection.drop_index.assert_not_called()

        self.assertEqual(
            _text_index_status(collection, apply=False, rebuild=True),
            "READY",
        )
        collection.drop_index.assert_called_once_with("contenido_chunk_text")
        collection.create_index.assert_called_once_with(
            [("contenido_chunk", "text")],
            name="contenido_chunk_text",
            default_language="spanish",
            language_override="language",
        )

    def test_traditional_index_check_requires_exact_current_key_definition(self):
        collection = MagicMock()
        collection.index_information.return_value = {
            "date_language": {"key": [("fecha", 1), ("idioma", 1)]},
            "text_content": {
                "key": [("_fts", "text"), ("_ftsx", 1)],
                "weights": {"contenido_texto": 1},
            },
        }

        self.assertTrue(_has_traditional_index(collection, [("fecha", 1), ("idioma", 1)]))
        self.assertTrue(_has_traditional_index(collection, [("contenido_texto", "text")]))
        self.assertFalse(_has_traditional_index(collection, [("fecha_publicacion", 1)]))


if __name__ == "__main__":
    unittest.main()
