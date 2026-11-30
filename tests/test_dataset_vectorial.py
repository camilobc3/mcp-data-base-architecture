import unittest
from unittest.mock import MagicMock

from models.entity.documento_original_entity import DocumentoOriginalEntity


def _make_doc(i: int) -> dict:
    content = "## Sección\n" + ("Palabra " * 320) + f"fin {i}."
    return {
        "doc_id": f"DOC-{i:03d}",
        "titulo": f"Doc {i}",
        "tipo_documento": "manual_tecnico",
        "modalidad": "bus",
        "version": "1.0",
        "fecha_publicacion": "2024-01-01T00:00:00Z",
        "url_fuente": f"https://example.com/{i}",
        "contenido_completo": "# Título\n\n" + content,
    }


def _make_image(i: int) -> dict:
    return {
        "codigo_imagen": f"IMG-{i:03d}",
        "titulo": f"Imagen {i}",
        "descripcion": "Descripción",
        "url_storage": f"https://example.com/{i}.jpg",
        "mime_type": "image/jpeg",
        "etiquetas": ["bus"],
        "metadata": {
            "modalidad": "bus",
            "tipo_dano": "corrosion",
            "vehiculo_id": None,
            "mantenimiento_id": None,
            "estacion_id": 1,
        },
    }


class DatasetValidationTest(unittest.TestCase):
    def test_validate_raw_documents_minimum_and_forbidden_topics(self):
        from business.chunking.validation import validate_raw_documents

        docs = [_make_doc(i) for i in range(100)]
        entities = validate_raw_documents(docs)
        self.assertEqual(len(entities), 100)
        self.assertIsInstance(entities[0], DocumentoOriginalEntity)

        docs_bad = docs.copy()
        docs_bad[0]["contenido_completo"] = "# T\n## S\nCP-05 climatización cabina cable aéreo " + ("x " * 320)
        with self.assertRaises(ValueError):
            validate_raw_documents(docs_bad)

    def test_validate_raw_documents_allows_null_fecha_url_and_short_content(self):
        from business.chunking.validation import validate_raw_documents

        docs = [_make_doc(i) for i in range(100)]
        docs[0]["fecha_publicacion"] = None
        docs[1]["fecha_publicacion"] = {"$date": "2026-11-12T00:00:00Z"}
        docs[2]["url_fuente"] = None
        docs[3]["contenido_completo"] = "# T\n## S\nTexto corto."
        entities = validate_raw_documents(docs)
        self.assertEqual(entities[0].fecha_publicacion.year, 1970)
        self.assertEqual(entities[1].fecha_publicacion.year, 2026)
        self.assertEqual(entities[2].url_fuente, "")
        self.assertEqual(entities[3].contenido_completo, "# T\n## S\nTexto corto.")

    def test_validate_raw_images_minimum(self):
        from business.chunking.validation import validate_raw_images

        images = [_make_image(i) for i in range(50)]
        entities = validate_raw_images(images)
        self.assertEqual(len(entities), 50)


class IngestionIdempotencyTest(unittest.TestCase):
    def test_ingest_documents_uses_counter_and_skips_existing(self):
        from scripts.vectorial.cargar_dataset_vectorial import ingest_documents

        docs = [_make_doc(i) for i in range(100)]
        doc_repo = MagicMock()
        chunk_repo = MagicMock()
        doc_repo.collection.name = "documentos_originales"
        chunk_repo.collection.name = "chunks_documentos"
        doc_repo.collection.find_one.return_value = None
        chunk_repo.collection.find_one.return_value = None

        counter = MagicMock()
        counter.obtenerSiguienteId.side_effect = list(range(1, 10000))

        class FakeEmbedder:
            model_name = "all-MiniLM-L6-v2"
            embedding_dimension = 384

            def embed_texts(self, texts):
                return [[0.0] * 384 for _ in texts]

        with unittest.mock.patch(
            "scripts.vectorial.cargar_dataset_vectorial.contador_para",
            return_value=counter,
        ):
            summary = ingest_documents(
                docs,
                strategy="sentence_aware",
                doc_repo=doc_repo,
                chunk_repo=chunk_repo,
                text_embedder=FakeEmbedder(),
                replace=False,
            )
        self.assertEqual(summary["documents_processed"], 100)
        self.assertGreater(summary["chunks_created_or_updated"], 0)
        self.assertTrue(doc_repo.create.called)


class ImagesOnlyCliTest(unittest.TestCase):
    def test_images_only_skips_document_loading_and_ingestion(self):
        from scripts.vectorial.cargar_dataset_vectorial import main

        images = [_make_image(i) for i in range(50)]
        with (
            unittest.mock.patch(
                "sys.argv",
                ["scripts.vectorial.cargar_dataset_vectorial", "--images-only", "--apply"],
            ),
            unittest.mock.patch("scripts.vectorial.cargar_dataset_vectorial.load_dotenv"),
            unittest.mock.patch(
                "scripts.vectorial.cargar_dataset_vectorial.load_json",
                return_value=images,
            ) as load_json_mock,
            unittest.mock.patch(
                "scripts.vectorial.cargar_dataset_vectorial.validate_raw_images"
            ) as validate_mock,
            unittest.mock.patch(
                "scripts.vectorial.cargar_dataset_vectorial.ImagenRepository"
            ) as image_repo_mock,
            unittest.mock.patch(
                "scripts.vectorial.cargar_dataset_vectorial.ingest_images",
                return_value={"images_processed": 50, "images_created_or_updated": 50, "images_skipped": 0},
            ) as ingest_mock,
        ):
            result = main()

        self.assertEqual(result, 0)
        load_json_mock.assert_called_once_with("raw_images.json")
        validate_mock.assert_called_once_with(images)
        image_repo_mock.assert_called_once_with()
        ingest_mock.assert_called_once_with(
            images,
            image_repo=image_repo_mock.return_value,
            replace=False,
        )


if __name__ == "__main__":
    unittest.main()
