import unittest
from unittest.mock import MagicMock, patch

from business.vector_search_service import VectorSearchService
from data.documento_chunk_repository import DocumentoChunkRepository
from data.vector_search import execute_text_search
from models.entity.busqueda_vectorial.documento_resultado_busqueda_entity import (
    DocumentoResultadoBusquedaEntity,
)


def document_result(document_id, chunk_id, score):
    return DocumentoResultadoBusquedaEntity(
        _id=document_id,
        doc_id=f"DOC-{document_id}",
        chunk_id=chunk_id,
        titulo_seccion="Sistema de frenos",
        tipo_documento="manual_tecnico",
        modalidad="bus",
        estrategia_chunking="sentence_aware",
        tipo_dano_relacionado="frenos",
        vehiculo_id=20,
        estacion_id=None,
        contenido_chunk=f"Contenido {chunk_id}",
        score=score,
    )


class TextSearchTest(unittest.TestCase):
    def setUp(self):
        self.collection = MagicMock()
        self.cursor = MagicMock()
        self.cursor.__iter__.return_value = iter([{"_id": 2, "score": 7.5}])
        self.cursor.sort.return_value = self.cursor
        self.cursor.limit.return_value = self.cursor
        self.collection.find.return_value = self.cursor

    def test_uses_existing_mongodb_text_index_and_applies_filters_and_limit(self):
        results = execute_text_search(
            self.collection,
            query="DOC-MAN-008 frenado",
            limit=10,
            filters={"estrategia_chunking": "sentence_aware", "vehiculo_id": 20},
            allowed_filter_fields=frozenset({"estrategia_chunking", "vehiculo_id"}),
            projection={"_id": 1, "doc_id": 1},
        )

        self.assertEqual(results, [{"_id": 2, "score": 7.5}])
        self.assertEqual(
            self.collection.find.call_args.args[0],
            {
                "$text": {"$search": "DOC-MAN-008 frenado"},
                "estrategia_chunking": "sentence_aware",
                "vehiculo_id": 20,
            },
        )
        self.assertEqual(
            self.collection.find.call_args.args[1],
            {"_id": 1, "doc_id": 1, "score": {"$meta": "textScore"}},
        )
        self.cursor.sort.assert_called_once_with([("score", {"$meta": "textScore"})])
        self.cursor.limit.assert_called_once_with(10)
        self.collection.find.assert_called_once_with(
            {
                "$text": {"$search": "DOC-MAN-008 frenado"},
                "estrategia_chunking": "sentence_aware",
                "vehiculo_id": 20,
            },
            {"_id": 1, "doc_id": 1, "score": {"$meta": "textScore"}},
            max_time_ms=5000,
        )

    def test_rejects_invalid_query_or_filter_before_mongo(self):
        arguments = {
            "query": "frenos",
            "limit": 5,
            "filters": {},
            "allowed_filter_fields": frozenset({"estrategia_chunking"}),
            "projection": {"_id": 1},
        }
        with self.assertRaisesRegex(ValueError, "no vacío"):
            execute_text_search(self.collection, **{**arguments, "query": " "})
        with self.assertRaisesRegex(ValueError, "no permitido"):
            execute_text_search(
                self.collection,
                **{**arguments, "filters": {"contenido_chunk": "frenos"}},
            )
        self.collection.find.assert_not_called()

    def test_repository_maps_text_results_to_document_entities(self):
        repository = DocumentoChunkRepository(client=MagicMock())
        expected = document_result(2, "DOC-2-SENT-001", 7.5)
        document = {
            "_id": expected._id,
            "doc_id": expected.doc_id,
            "chunk_id": expected.chunk_id,
            "titulo_seccion": expected.titulo_seccion,
            "tipo_documento": expected.tipo_documento,
            "modalidad": expected.modalidad,
            "estrategia_chunking": expected.estrategia_chunking,
            "tipo_dano_relacionado": expected.tipo_dano_relacionado,
            "vehiculo_id": expected.vehiculo_id,
            "estacion_id": expected.estacion_id,
            "contenido_chunk": expected.contenido_chunk,
            "score": expected.score,
        }

        with patch(
            "data.documento_chunk_repository.execute_text_search",
            return_value=[document],
        ) as search:
            results = repository.buscar_textual(
                "frenos",
                limit=3,
                filters={"estrategia_chunking": "sentence_aware"},
            )

        self.assertEqual(results, [expected])
        search.assert_called_once()


class HybridSearchServiceTest(unittest.TestCase):
    def setUp(self):
        self.chunk_repository = MagicMock()
        self.text_embedder = MagicMock()
        self.text_embedder.embed_texts.return_value = [[0.1] * 384]
        self.service = VectorSearchService(
            chunk_repository=self.chunk_repository,
            image_repository=MagicMock(),
            text_embedder=self.text_embedder,
            multimodal_embedder=MagicMock(),
        )
        self.chunk_repository.buscar_vectorial.return_value = [
            document_result(1, "C1", 0.94),
            document_result(3, "C3", 0.81),
        ]
        self.chunk_repository.buscar_textual.return_value = [
            document_result(2, "C2", 12.4),
            document_result(3, "C3", 8.6),
        ]

    def test_fuses_both_rankings_deduplicates_and_preserves_source_scores(self):
        results = self.service.buscar_documentos_hibrida(
            " frenos DOC-MAN-008 ",
            limit=5,
            estrategia_chunking="sentence_aware",
            vehiculo_id=20,
        )

        self.assertEqual(self.text_embedder.embed_texts.call_args.args[0], ["frenos DOC-MAN-008"])
        self.chunk_repository.buscar_vectorial.assert_called_once_with(
            [0.1] * 384,
            index_name="vs_chunks_documentos_embedding",
            limit=25,
            filters={"estrategia_chunking": "sentence_aware", "vehiculo_id": 20},
        )
        self.chunk_repository.buscar_textual.assert_called_once_with(
            "frenos DOC-MAN-008",
            limit=25,
            filters={"estrategia_chunking": "sentence_aware", "vehiculo_id": 20},
        )
        self.assertEqual([item.chunk_id for item in results], ["C3", "C1", "C2"])
        self.assertEqual(results[0].posicion_vectorial, 2)
        self.assertEqual(results[0].posicion_textual, 2)
        self.assertEqual(results[0].score_vectorial, 0.81)
        self.assertEqual(results[0].score_textual, 8.6)
        self.assertGreater(results[0].score_hibrido, results[1].score_hibrido)
        self.assertIsNone(results[1].score_textual)
        self.assertEqual(len(results), 3)

    def test_hybrid_search_rejects_blank_query_and_invalid_limit(self):
        with self.assertRaisesRegex(ValueError, "no vacío"):
            self.service.buscar_documentos_hibrida(" ")
        with self.assertRaisesRegex(ValueError, "limit"):
            self.service.buscar_documentos_hibrida("frenos", limit=0)
        self.chunk_repository.buscar_vectorial.assert_not_called()
        self.chunk_repository.buscar_textual.assert_not_called()


if __name__ == "__main__":
    unittest.main()
