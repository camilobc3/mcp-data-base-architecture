from __future__ import annotations

from typing import Protocol, runtime_checkable


@runtime_checkable
class TextEmbedder(Protocol):
    model_name: str
    embedding_dimension: int

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        ...


@runtime_checkable
class MultimodalEmbedder(Protocol):
    model_name: str
    embedding_dimension: int

    def embed_images(self, image_sources: list[str]) -> list[list[float]]:
        ...

    def embed_captions(self, captions: list[str]) -> list[list[float]]:
        ...
