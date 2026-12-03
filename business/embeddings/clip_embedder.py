from __future__ import annotations

import ipaddress
import socket
from io import BytesIO
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from business.embeddings.contracts import MultimodalEmbedder
from business.embeddings.validation import validate_embeddings


_MAX_IMAGE_BYTES = 10 * 1024 * 1024
_MAX_IMAGE_PIXELS = 40_000_000


def _validate_public_image_url(url: str) -> None:
    parsed = urlsplit(url)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("La URL de imagen debe usar HTTP(S) y contener un host")
    if parsed.username is not None or parsed.password is not None:
        raise ValueError("La URL de imagen no puede incluir credenciales")
    expected_port = 443 if parsed.scheme == "https" else 80
    if parsed.port not in (None, expected_port):
        raise ValueError("La URL de imagen solo puede usar los puertos HTTP/HTTPS predeterminados")
    try:
        addresses = socket.getaddrinfo(parsed.hostname, parsed.port or expected_port, type=socket.SOCK_STREAM)
    except OSError as error:
        raise ValueError("No se pudo resolver el host de la URL de imagen") from error
    if not addresses or any(not ipaddress.ip_address(item[4][0]).is_global for item in addresses):
        raise ValueError("La URL de imagen debe resolver a una dirección pública")


class _PublicImageRedirectHandler(HTTPRedirectHandler):
    def redirect_request(self, request, file_pointer, code, message, headers, new_url):
        _validate_public_image_url(new_url)
        return super().redirect_request(request, file_pointer, code, message, headers, new_url)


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
        parsed_source = urlsplit(source)
        if parsed_source.scheme in {"http", "https"}:
            _validate_public_image_url(source)
            opener = build_opener(_PublicImageRedirectHandler())
            request = Request(source, headers={"User-Agent": "TransMasivo-MCP"})
            with opener.open(request, timeout=20) as response:
                data = response.read(_MAX_IMAGE_BYTES + 1)
        else:
            if parsed_source.scheme:
                raise ValueError("La URL de imagen solo puede usar HTTP(S)")
            path = Path(source)
            if not path.exists():
                raise ValueError(f"No existe la imagen local: {source}")
            if path.stat().st_size > _MAX_IMAGE_BYTES:
                raise ValueError("La imagen local supera el tamaño máximo de 10 MiB")
            with path.open("rb") as file:
                data = file.read(_MAX_IMAGE_BYTES + 1)

        if len(data) > _MAX_IMAGE_BYTES:
            raise ValueError("La imagen supera el tamaño máximo de 10 MiB")
        with Image.open(BytesIO(data)) as image:
            if image.width * image.height > _MAX_IMAGE_PIXELS:
                raise ValueError("La imagen supera el máximo de 40 megapíxeles")
            return image.convert("RGB")
