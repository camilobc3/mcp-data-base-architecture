import unittest

from models.entity.documento_original_entity import DocumentoOriginalEntity


def _doc(content: str) -> DocumentoOriginalEntity:
    return DocumentoOriginalEntity(
        _id=1,
        doc_id="DOC-TEST-001",
        titulo="Manual",
        tipo_documento="manual_tecnico",
        modalidad="bus",
        version="1.0",
        fecha_publicacion=__import__("datetime").datetime(2024, 1, 1, tzinfo=__import__("datetime").timezone.utc),
        url_fuente="https://example.com/doc",
        contenido_completo=content,
    )


class SentenceAwareChunkingTest(unittest.TestCase):
    def test_ignores_h1_and_starts_at_h2(self):
        from business.chunking.sentence_aware import SentenceAwareChunkingStrategy

        doc = _doc(
            "# Título principal\n\n"
            "## Sección A\n"
            "Primera oración. Segunda oración.\n\n"
            "## Sección B\n"
            "Tercera oración."
        )
        chunks = SentenceAwareChunkingStrategy(max_sentences=5, overlap_sentences=1).chunk(doc)
        self.assertEqual([c.titulo_seccion for c in chunks], ["Sección A", "Sección B"])
        self.assertTrue(all("Título principal" not in c.contenido_chunk for c in chunks))
        self.assertTrue(all(c.estrategia_chunking == "sentence_aware" for c in chunks))

    def test_max_sentences_and_overlap(self):
        from business.chunking.sentence_aware import SentenceAwareChunkingStrategy

        sentences = ". ".join([f"Oración {i}" for i in range(1, 8)]) + "."
        doc = _doc(f"## Sección\n{sentences}")
        chunks = SentenceAwareChunkingStrategy(max_sentences=5, overlap_sentences=1).chunk(doc)
        self.assertEqual(len(chunks), 2)
        self.assertIn("Oración 5", chunks[0].contenido_chunk)
        self.assertIn("Oración 5", chunks[1].contenido_chunk)  # overlap
        self.assertEqual(chunks[0].orden_chunk, 1)
        self.assertEqual(chunks[1].orden_chunk, 2)


class SemanticChunkingTest(unittest.TestCase):
    def test_groups_by_similarity_and_threshold(self):
        from business.chunking.semantic import SemanticChunkingStrategy

        class FakeEmbedder:
            model_name = "fake-model"
            embedding_dimension = 3

            def embed_texts(self, texts):
                # Two similar sentences, then a different one.
                mapping = {
                    "A uno.": [1.0, 0.0, 0.0],
                    "A dos.": [0.99, 0.01, 0.0],
                    "B uno.": [0.0, 1.0, 0.0],
                }
                return [mapping[t] for t in texts]

        doc = _doc("## Sección\nA uno. A dos. B uno.")
        strategy = SemanticChunkingStrategy(FakeEmbedder(), similarity_threshold=0.8, max_sentences=8)
        chunks = strategy.chunk(doc)
        self.assertEqual(len(chunks), 2)
        self.assertIn("A uno.", chunks[0].contenido_chunk)
        self.assertIn("A dos.", chunks[0].contenido_chunk)
        self.assertIn("B uno.", chunks[1].contenido_chunk)
        self.assertEqual(chunks[0].estrategia_chunking, "semantic")


class ChunkingServiceDipTest(unittest.TestCase):
    def test_strategy_can_be_swapped(self):
        from business.chunking.service import ChunkingService

        doc = _doc("## Sección\nUno. Dos. Tres. Cuatro. Cinco. Seis.")
        service = ChunkingService()
        service.use_strategy("sentence_aware", max_sentences=5, overlap_sentences=1)
        chunks_a = service.chunk_document(doc)
        self.assertTrue(all(c.estrategia_chunking == "sentence_aware" for c in chunks_a))

        class FakeEmbedder:
            model_name = "fake-model"
            embedding_dimension = 2

            def embed_texts(self, texts):
                return [[1.0, 0.0] for _ in texts]

        service.use_strategy("semantic", text_embedder=FakeEmbedder(), similarity_threshold=0.8)
        chunks_b = service.chunk_document(doc)
        self.assertTrue(all(c.estrategia_chunking == "semantic" for c in chunks_b))


if __name__ == "__main__":
    unittest.main()
