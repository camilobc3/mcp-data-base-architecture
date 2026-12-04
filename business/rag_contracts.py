from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, Protocol


@dataclass(frozen=True)
class RAGEvidence:
    reference: str
    kind: Literal["document", "image"]
    source_id: int
    identifier: str
    title: str
    text: str
    score: float
    image_url: str | None = None
    mime_type: str | None = None
    chunk_id: str | None = None


@dataclass(frozen=True)
class GeneratedRAGAnswer:
    answer: str
    citations: tuple[str, ...]
    sufficient_evidence: bool


class MultimodalRAGGenerator(Protocol):
    def generate(
        self,
        question: str,
        evidence: list[RAGEvidence],
    ) -> GeneratedRAGAnswer:
        ...
