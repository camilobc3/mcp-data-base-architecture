import unittest
from unittest.mock import MagicMock, patch

from business.vector_search_service import VectorSearchService
from data.documento_chunk_repository import DocumentoChunkRepository
from data.imagen_repository import ImagenRepository
from data.vector_search import execute_vector_search
from models.entity.busqueda_vectorial.documento_resultado_busqueda_entity import (
    DocumentoResultadoBusquedaEntity,
)
from models.entity.busqueda_vectorial.imagen_embedding_busqueda_entity import (
    ImagenEmbeddingBusquedaEntity,
)
from models.entity.busqueda_vectorial.imagen_resultado_busqueda_entity import (
    ImagenResultadoBusquedaEntity,
)
from models.entity.embebidos.imagen_metadata import ImagenMetadata


class VectorSearchRepositoryTest(unittest.TestCase):
    def setUp(self):
        self.collection = MagicMock()
        self.cursor = MagicMock()
        self.cursor.__enter__.return_value = self.cursor
        self.cursor.__iter__.return_value = iter([{"_id": 4, "score": 0.9}])
        self.collection.aggregate.return_value = self.cursor

    def test_builds_vector_search_with_filter_projection_and_timeout(self):
        results = execute_vector_search(
            self.collection,
            index_name="vector_index_vehiculos",
            path="embedding",
            query_vector=[0.1, 0.2, 0.3],
            expected_dimensions=3,
            limit=5,
            filters={"vehiculo_id": 8, "estrategia_chunking": "semantic"},
            allowed_filter_fields=frozenset({"vehiculo_id", "estrategia_chunking"}),
            projection={"_id": 1, "contenido_chunk": 1},
        )

        self.assertEqual(results, [{"_id": 4, "score": 0.9}])
        pipeline = self.collection.aggregate.call_args.args[0]
        self.assertEqual(pipeline[0]["$vectorSearch"]["index"], "vector_index_vehiculos")
        self.assertEqual(pipeline[0]["$vectorSearch"]["path"], "embedding")
        self.assertEqual(pipeline[0]["$vectorSearch"]["numCandidates"], 100)
        self.assertEqual(
            pipeline[0]["$vectorSearch"]["filter"],
            {"$and": [
                {"vehiculo_id": {"$eq": 8}},
                {"estrategia_chunking": {"$eq": "semantic"}},
            ]},
        )
        self.assertEqual(
            pipeline[1]["$project"],
            {"_id": 1, "contenido_chunk": 1, "score": {"$meta": "vectorSearchScore"}},
        )
        self.collection.aggregate.assert_called_once_with(
            pipeline, maxTimeMS=5000, allowDiskUse=False
        )

    def test_rejects_bad_vectors_limits_and_filter_paths_before_mongo(self):
        def call(**changes):
            arguments = {
                "index_name": "vector_index",
                "path": "embedding",
                "query_vector": [0.1, 0.2],
                "expected_dimensions": 2,
                "limit": 5,
                "filters": {},
                "allowed_filter_fields": frozenset({"known"}),
                "projection": {"_id": 1},
            }
            arguments.update(changes)
            return execute_vector_search(self.collection, **arguments)
        with self.assertRaisesRegex(ValueError, "dimensión"):
            call(query_vector=[0.1])
        with self.assertRaisesRegex(ValueError, "limit"):
            call(limit=101)
        with self.assertRaisesRegex(ValueError, "no permitido"):
            call(filters={"unknown": 1})
        with self.assertRaisesRegex(ValueError, "finito"):
            call(query_vector=[float("nan"), 0.2])
        self.collection.aggregate.assert_not_called()

    def test_collection_repositories_convert_projected_documents_to_result_entities(self):
        chunk_document = {
            "_id": 3,
            "doc_id": "DOC-1",
            "chunk_id": "DOC-1-SEM-001",
            "titulo_seccion": "Frenos",
            "tipo_documento": "manual",
            "modalidad": "BUS",
            "estrategia_chunking": "semantic",
            "tipo_dano_relacionado": "frenos",
            "vehiculo_id": 9,
            "estacion_id": None,
            "contenido_chunk": "Revisar el sistema de frenos.",
            "score": 0.91,
        }
        image_doc = {
            "_id": 7,
            "codigo_imagen": "IMG-7",
            "titulo": "Daño en puerta",
            "descripcion": "Puerta del vehículo con daño",
            "url_storage": "https://images.example/image.png",
            "mime_type": "image/png",
            "etiquetas": ["puerta"],
            "metadata": {
                "modalidad": "BUS",
                "tipo_dano": "puerta",
                "vehiculo_id": 12,
                "mantenimiento_id": None,
                "estacion_id": None,
            },
            "score": 0.8,
        }
        chunk_repository = DocumentoChunkRepository(client=MagicMock())
        image_repository = ImagenRepository(client=MagicMock())

        with patch(
            "data.documento_chunk_repository.execute_vector_search",
            return_value=[chunk_document],
        ), patch(
            "data.imagen_repository.execute_vector_search",
            return_value=[image_doc],
        ):
            chunks = chunk_repository.buscar_vectorial(
                [0.1] * 384, index_name="vector_index", limit=1, filters={}
            )
            images = image_repository.buscar_vectorial(
                [0.1] * 512,
                index_name="vector_index",
                path="embedding_imagen",
                limit=1,
                filters={},
            )

        self.assertIsInstance(chunks[0], DocumentoResultadoBusquedaEntity)
        self.assertEqual(chunks[0].score, 0.91)
        self.assertIsInstance(images[0], ImagenResultadoBusquedaEntity)
        self.assertEqual(images[0].metadata.tipo_dano, "puerta")

    def test_image_repository_owns_embedding_lookup(self):
        repository = ImagenRepository(client=MagicMock())
        repository.collection.find_one.return_value = {"embedding_imagen": [0.4] * 512}

        result = repository.obtener_embedding_imagen(22)

        repository.collection.find_one.assert_called_once_with(
            {"_id": 22}, {"embedding_imagen": 1}
        )
        self.assertEqual(result, ImagenEmbeddingBusquedaEntity([0.4] * 512))

        repository.collection.find_one.return_value = None
        self.assertIsNone(repository.obtener_embedding_imagen(987))

        repository.collection.find_one.return_value = {}
        self.assertEqual(
            repository.obtener_embedding_imagen(22),
            ImagenEmbeddingBusquedaEntity(None),
        )

    def test_absence_scan_reads_only_chunk_text_in_bounded_pages(self):
        repository = DocumentoChunkRepository(client=MagicMock())
        cursor = MagicMock()
        cursor.__enter__.return_value = cursor
        cursor.sort.return_value = cursor
        cursor.skip.return_value = cursor
        cursor.limit.return_value = cursor
        cursor.max_time_ms.return_value = cursor
        cursor.__iter__.return_value = iter([{
            "_id": 3,
            "doc_id": "DOC-1",
            "titulo_seccion": "Frenos",
            "contenido_chunk": "Contenido",
        }])
        repository.collection.find.return_value = cursor

        result = repository.listar_contenido_para_verificacion(limit=100, offset=50)

        repository.collection.find.assert_called_once_with(
            {},
            {"_id": 1, "doc_id": 1, "titulo_seccion": 1, "contenido_chunk": 1},
        )
        cursor.sort.assert_called_once_with("_id", 1)
        cursor.skip.assert_called_once_with(50)
        cursor.limit.assert_called_once_with(100)
        self.assertEqual(result[0]["contenido_chunk"], "Contenido")


class FakeTextEmbedder:
    def embed_texts(self, texts):
        self.texts = texts
        return [[0.1] * 384]


class FakeMultimodalEmbedder:
    def embed_captions(self, captions):
        self.captions = captions
        return [[0.2] * 512]

    def embed_images(self, sources):
        self.sources = sources
        return [[0.3] * 512]


def document_result():
    return DocumentoResultadoBusquedaEntity(
        _id=3,
        doc_id="DOC-1",
        chunk_id="DOC-1-SEM-001",
        titulo_seccion="Frenos",
        tipo_documento="manual",
        modalidad="BUS",
        estrategia_chunking="semantic",
        tipo_dano_relacionado="frenos",
        vehiculo_id=9,
        estacion_id=None,
        contenido_chunk="Revisar el sistema de frenos.",
        score=0.91,
    )


def image_document(score=0.8):
    return ImagenResultadoBusquedaEntity(
        _id=7,
        codigo_imagen="IMG-7",
        titulo="Daño en puerta",
        descripcion="Puerta del vehículo con daño",
        url_storage="https://images.example/image.png",
        mime_type="image/png",
        etiquetas=["puerta"],
        metadata=ImagenMetadata(
            modalidad="BUS",
            tipo_dano="puerta",
            vehiculo_id=12,
            mantenimiento_id=None,
            estacion_id=None,
        ),
        score=score,
    )


class VectorSearchServiceTest(unittest.TestCase):
    def setUp(self):
        self.chunk_repository = MagicMock()
        self.image_repository = MagicMock()
        self.text_embedder = FakeTextEmbedder()
        self.multimodal_embedder = FakeMultimodalEmbedder()
        self.service = VectorSearchService(
            chunk_repository=self.chunk_repository,
            image_repository=self.image_repository,
            text_embedder=self.text_embedder,
            multimodal_embedder=self.multimodal_embedder,
        )

    def test_document_search_embeds_text_and_uses_repository_fields(self):
        self.chunk_repository.buscar_vectorial.return_value = [document_result()]

        results = self.service.buscar_documentos(
            "  frenos  ", estrategia_chunking="semantic", vehiculo_id=9
        )

        self.assertEqual(self.text_embedder.texts, ["frenos"])
        self.chunk_repository.buscar_vectorial.assert_called_once_with(
            [0.1] * 384,
            index_name="vs_chunks_documentos_embedding",
            limit=5,
            filters={"estrategia_chunking": "semantic", "vehiculo_id": 9},
        )
        self.assertEqual(results[0].documento_id, 3)
        self.assertEqual(results[0].score_similitud, 0.91)

    def test_text_to_image_search_uses_clip_text_path_and_nested_metadata_filters(self):
        self.image_repository.buscar_vectorial.return_value = [image_document()]

        results = self.service.buscar_imagenes_por_texto(
            "  puerta dañada  ", vehiculo_id=12, tipo_dano="puerta"
        )

        self.assertEqual(self.multimodal_embedder.captions, ["puerta dañada"])
        self.image_repository.buscar_vectorial.assert_called_once_with(
            [0.2] * 512,
            index_name="vs_imagenes_embedding_imagen",
            path="embedding_texto",
            limit=5,
            filters={"metadata.vehiculo_id": 12, "metadata.tipo_dano": "puerta"},
        )
        self.assertEqual(results[0].imagen_id, 7)
        self.assertEqual(results[0].url_storage, "https://images.example/image.png")
        self.assertEqual(results[0].metadata.tipo_dano, "puerta")
        self.assertEqual(results[0].score_similitud, 0.8)

    def test_similar_images_by_id_reuses_stored_image_vector(self):
        self.image_repository.obtener_embedding_imagen.return_value = (
            ImagenEmbeddingBusquedaEntity([0.4] * 512)
        )
        self.image_repository.buscar_vectorial.return_value = [image_document()]

        self.service.buscar_imagenes_similares(imagen_id=22)

        self.image_repository.obtener_embedding_imagen.assert_called_once_with(22)
        self.assertFalse(hasattr(self.multimodal_embedder, "sources"))
        self.assertEqual(
            self.image_repository.buscar_vectorial.call_args.kwargs["path"],
            "embedding_imagen",
        )

    def test_external_image_source_and_image_to_text_use_text_embedding_path(self):
        self.image_repository.buscar_vectorial.return_value = [image_document()]

        self.service.buscar_texto_por_imagen(imagen_url="https://images.example/query.png")

        self.assertEqual(
            self.multimodal_embedder.sources,
            ["https://images.example/query.png"],
        )
        self.assertEqual(
            self.image_repository.buscar_vectorial.call_args.kwargs["path"],
            "embedding_texto",
        )

    def test_image_query_requires_one_source_and_reports_missing_ids(self):
        with self.assertRaisesRegex(ValueError, "exactamente uno"):
            self.service.buscar_imagenes_similares()
        with self.assertRaisesRegex(ValueError, "exactamente uno"):
            self.service.buscar_imagenes_similares(imagen_id=2, ruta_archivo="image.png")

        self.image_repository.obtener_embedding_imagen.return_value = None
        with self.assertRaisesRegex(ValueError, "No existe"):
            self.service.buscar_imagenes_similares(imagen_id=987)

        self.image_repository.obtener_embedding_imagen.return_value = (
            ImagenEmbeddingBusquedaEntity(None)
        )
        with self.assertRaisesRegex(ValueError, "no tiene embedding_imagen"):
            self.service.buscar_imagenes_similares(imagen_id=22)
        self.image_repository.buscar_vectorial.assert_not_called()


if __name__ == "__main__":
    unittest.main()
