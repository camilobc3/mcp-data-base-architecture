from __future__ import annotations

from business.chunking.base import ChunkingStrategy
from business.chunking.contracts import ChunkDraft
from business.chunking.factory import available_chunking_strategies, build_chunking_strategy
from models.entity.documento_original_entity import DocumentoOriginalEntity


class ChunkingService:
    def __init__(self, strategy: ChunkingStrategy | None = None):
        self._strategy = strategy

    @property
    def strategy(self) -> ChunkingStrategy | None:
        return self._strategy

    def set_strategy(self, strategy: ChunkingStrategy) -> None:
        self._strategy = strategy

    def use_strategy(self, name: str, **kwargs) -> ChunkingStrategy:
        self._strategy = build_chunking_strategy(name, **kwargs)
        return self._strategy

    def chunk_document(self, document: DocumentoOriginalEntity) -> list[ChunkDraft]:
        if self._strategy is None:
            raise ValueError("No hay estrategia de chunking configurada")
        drafts = self._strategy.chunk(document)
        # Normaliza orden secuencial por documento/estrategia.
        for idx, draft in enumerate(drafts, start=1):
            draft.orden_chunk = idx
        return drafts

    @staticmethod
    def available_strategies() -> list[str]:
        return available_chunking_strategies()
