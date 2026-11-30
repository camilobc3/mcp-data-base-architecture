from __future__ import annotations

from typing import Any

from business.chunking.base import ChunkingStrategy
from business.chunking.semantic import SemanticChunkingStrategy
from business.chunking.sentence_aware import SentenceAwareChunkingStrategy


def build_chunking_strategy(name: str, **kwargs: Any) -> ChunkingStrategy:
    normalized = (name or "").strip().lower().replace("-", "_")
    if normalized == "sentence_aware":
        allowed = {"max_sentences", "overlap_sentences"}
        return SentenceAwareChunkingStrategy(**{k: v for k, v in kwargs.items() if k in allowed and v is not None})
    if normalized == "semantic":
        if "text_embedder" not in kwargs or kwargs["text_embedder"] is None:
            raise ValueError("SemanticChunkingStrategy requiere text_embedder")
        allowed = {"text_embedder", "similarity_threshold", "min_sentences", "max_sentences"}
        return SemanticChunkingStrategy(**{k: v for k, v in kwargs.items() if k in allowed and v is not None})
    raise ValueError(f"Estrategia de chunking no soportada: {name}")


def available_chunking_strategies() -> list[str]:
    return ["sentence_aware", "semantic"]
