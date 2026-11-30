from __future__ import annotations

from io import BytesIO
from pathlib import Path
from urllib.request import urlopen

from business.embeddings.contracts import MultimodalEmbedder
from business.embeddings.validation import validate_embeddings


class ClipMultimodalEmbedder:
    def __init__(self, model_name: str = "openai/clip-vit-base-patch32", batch_size: int = 16):
        self.model_name = model_name
        self.embedding_dimension = 512
        self.batch_size = batch_size
        self._model = None
        self._processor = None
        self._torch = None

    def _get_components(self):
        if self._model is None or self._processor is None:
            try:
                import torch
                from transformers import CLIPModel, CLIPProcessor
            except Exception as exc:  # pragma: no cover - depende de entorno
                raise RuntimeError(
                    "transformers/torch/Pillow no están instalados. Instala requirements.txt"
                ) from exc
            self._torch = torch
            self._processor = CLIPProcessor.from_pretrained(self.model_name)
            self._model = CLIPModel.from_pretrained(self.model_name)
            self._model.eval()
        return self._model, self._processor, self._torch

    def embed_captions(self, captions: list[str]) -> list[list[float]]:
        if not captions:
            return []
        if not all(isinstance(c, str) and c.strip() for c in captions):
            raise ValueError("Todos los captions deben ser strings no vacíos")
        model, processor, torch = self._get_components()
        vectors: list[list[float]] = []
        for start in range(0, len(captions), self.batch_size):
            batch = captions[start:start + self.batch_size]
            inputs = processor(text=batch, return_tensors="pt", padding=True, truncation=True)
            with torch.no_grad():
                features = model.get_text_features(**inputs)
                features = features / features.norm(p=2, dim=-1, keepdim=True)
            vectors.extend(features.cpu().tolist())
        return validate_embeddings(vectors, expected_dim=self.embedding_dimension, name="embedding_texto")

    def embed_images(self, image_sources: list[str]) -> list[list[float]]:
        if not image_sources:
            return []
        model, processor, torch = self._get_components()
        vectors: list[list[float]] = []
        for start in range(0, len(image_sources), self.batch_size):
            batch_sources = image_sources[start:start + self.batch_size]
            images = [self._load_image(src) for src in batch_sources]
            inputs = processor(images=images, return_tensors="pt")
            with torch.no_grad():
                features = model.get_image_features(**inputs)
                features = features / features.norm(p=2, dim=-1, keepdim=True)
            vectors.extend(features.cpu().tolist())
        return validate_embeddings(vectors, expected_dim=self.embedding_dimension, name="embedding_imagen")

    @staticmethod
    def _load_image(source: str):
        try:
            from PIL import Image
        except Exception as exc:  # pragma: no cover - depende de entorno
            raise RuntimeError("Pillow no está instalado. Instala requirements.txt") from exc
        if not isinstance(source, str) or not source.strip():
            raise ValueError("La ruta/URL de imagen debe ser string no vacío")
        if source.startswith("http://") or source.startswith("https://"):
            with urlopen(source, timeout=20) as response:  # nosec - URL proviene de dataset controlado
                data = response.read()
            return Image.open(BytesIO(data)).convert("RGB")
        path = Path(source)
        if not path.exists():
            raise ValueError(f"No existe la imagen local: {source}")
        with path.open("rb") as fh:
            return Image.open(BytesIO(fh.read())).convert("RGB")
