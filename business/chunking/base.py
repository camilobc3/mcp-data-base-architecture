from __future__ import annotations

from typing import Protocol

from business.chunking.contracts import ChunkDraft
from models.entity.documento_original_entity import DocumentoOriginalEntity


class ChunkingStrategy(Protocol):
    name: str

    def chunk(self, document: DocumentoOriginalEntity) -> list[ChunkDraft]:
        ...
