import unittest

from business.embeddings.validation import validate_embedding


class EmbeddingValidationTest(unittest.TestCase):
    def test_validate_embedding_dimension_and_finiteness(self):
        ok = validate_embedding([0.1, 0.2, 0.3], expected_dim=3, name="emb")
        self.assertEqual(ok, [0.1, 0.2, 0.3])
        with self.assertRaises(ValueError):
            validate_embedding([0.1, 0.2], expected_dim=3, name="emb")
        with self.assertRaises(ValueError):
            validate_embedding([0.1, float("nan"), 0.3], expected_dim=3, name="emb")
        with self.assertRaises(ValueError):
            validate_embedding([0.1, True, 0.3], expected_dim=3, name="emb")


class FakeTextEmbedderContractTest(unittest.TestCase):
    def test_batch_shape(self):
        from business.embeddings.sentence_transformer import SentenceTransformerTextEmbedder

        embedder = SentenceTransformerTextEmbedder.__new__(SentenceTransformerTextEmbedder)
        embedder.model_name = "fake"
        embedder.embedding_dimension = 3
        embedder.batch_size = 2
        embedder._model = type("M", (), {"encode": lambda self, texts, **kw: [[0.0, 1.0, 0.0] for _ in texts]})()
        vectors = embedder.embed_texts(["a", "b"])
        self.assertEqual(len(vectors), 2)
        self.assertEqual(len(vectors[0]), 3)


if __name__ == "__main__":
    unittest.main()
