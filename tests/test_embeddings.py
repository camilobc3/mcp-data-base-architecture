import unittest
import socket
import tempfile
from pathlib import Path
from unittest.mock import patch

from PIL import Image

from business.embeddings.validation import validate_embedding
from business.embeddings.clip_embedder import ClipMultimodalEmbedder, validate_public_image_url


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


class PublicImageUrlValidationTest(unittest.TestCase):
    @patch(
        "data.image_storage_client.socket.getaddrinfo",
        return_value=[(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("8.8.8.8", 443))],
    )
    def test_allows_urls_resolving_to_public_addresses(self, _resolve):
        validate_public_image_url("https://images.example/image.png")

    @patch(
        "data.image_storage_client.socket.getaddrinfo",
        return_value=[(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("127.0.0.1", 80))],
    )
    def test_rejects_urls_resolving_to_local_addresses(self, _resolve):
        with self.assertRaisesRegex(ValueError, "dirección pública"):
            validate_public_image_url("http://localhost/image.png")


class LocalImageSourceTest(unittest.TestCase):
    def test_load_image_accepts_absolute_windows_paths(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            image_path = Path(temporary_directory) / "autobus.png"
            Image.new("RGB", (2, 2), color=(0, 0, 255)).save(image_path)

            image = ClipMultimodalEmbedder._load_image(str(image_path))

        self.assertEqual(image.size, (2, 2))
        self.assertEqual(image.mode, "RGB")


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
