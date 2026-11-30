from __future__ import annotations

from business.embeddings.contracts import TextEmbedder
from business.embeddings.validation import validate_embeddings


class SentenceTransformerTextEmbedder:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2", batch_size: int = 32):
        self.model_name = model_name
        self.embedding_dimension = 384
        self.batch_size = batch_size
        self._model = None

    def _get_model(self):
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer
            except Exception as exc:  # pragma: no cover - depende de entorno
                raise RuntimeError(
                    "sentence-transformers no está instalado. Agrega/instala dependencias de requirements.txt"
                ) from exc
            self._model = SentenceTransformer(self.model_name)
        return self._model

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        if not all(isinstance(t, str) and t.strip() for t in texts):
            raise ValueError("Todos los textos a vectorizar deben ser strings no vacíos")
        model = self._get_model()
        vectors = model.encode(
            texts,
            batch_size=self.batch_size,
            show_progress_bar=False,
            normalize_embeddings=True,
        )
        raw = [v.tolist() if hasattr(v, "tolist") else list(v) for v in vectors]
        return validate_embeddings(raw, expected_dim=self.embedding_dimension, name="text_embedding")
