from __future__ import annotations

import math

from business.chunking.base import ChunkingStrategy
from business.chunking.contracts import ChunkDraft
from business.chunking.markdown_sections import extract_h2_sections
from business.chunking.text_utils import split_sentences
from models.entity.documento_original_entity import DocumentoOriginalEntity


class SemanticChunkingStrategy:
    name = "semantic"

    def __init__(
        self,
        text_embedder,
        similarity_threshold: float = 0.8,
        min_sentences: int = 1,
        max_sentences: int = 8,
    ):
        if not 0.75 <= similarity_threshold <= 0.85:
            raise ValueError("similarity_threshold debe estar entre 0.75 y 0.85")
        if min_sentences < 1:
            raise ValueError("min_sentences debe ser >= 1")
        if max_sentences < min_sentences:
            raise ValueError("max_sentences debe ser >= min_sentences")
        self.text_embedder = text_embedder
        self.similarity_threshold = similarity_threshold
        self.min_sentences = min_sentences
        self.max_sentences = max_sentences

    def chunk(self, document: DocumentoOriginalEntity) -> list[ChunkDraft]:
        sections = extract_h2_sections(document.contenido_completo)
        drafts: list[ChunkDraft] = []
        orden = 1
        for section in sections:
            sentences = split_sentences(section.contenido)
            if not sentences:
                continue
            vectors = self.text_embedder.embed_texts(sentences)
            if len(vectors) != len(sentences):
                raise ValueError("El embedder devolvió cantidad de vectores distinta a las oraciones")
            current = [sentences[0]]
            current_vecs = [vectors[0]]
            for idx in range(1, len(sentences)):
                sim = _cosine_similarity(_centroid(current_vecs), vectors[idx])
                if sim >= self.similarity_threshold and len(current) < self.max_sentences:
                    current.append(sentences[idx])
                    current_vecs.append(vectors[idx])
                else:
                    drafts.append(self._draft(document, section.titulo_seccion, orden, current))
                    orden += 1
                    current = [sentences[idx]]
                    current_vecs = [vectors[idx]]
            if current:
                drafts.append(self._draft(document, section.titulo_seccion, orden, current))
                orden += 1
        return drafts

    def _draft(self, document: DocumentoOriginalEntity, titulo_seccion: str, orden: int, sentences: list[str]) -> ChunkDraft:
        return ChunkDraft(
            doc_id=document.doc_id,
            orden_chunk=orden,
            titulo_seccion=titulo_seccion,
            tipo_documento=document.tipo_documento,
            modalidad=document.modalidad,
            estrategia_chunking=self.name,
            modelo_embedding=getattr(self.text_embedder, "model_name", "all-MiniLM-L6-v2"),
            tipo_dano_relacionado=None,
            vehiculo_id=None,
            estacion_id=None,
            contenido_chunk=" ".join(sentences).strip(),
        )


def _centroid(vectors: list[list[float]]) -> list[float]:
    if not vectors:
        return []
    dims = len(vectors[0])
    acc = [0.0] * dims
    for vector in vectors:
        if len(vector) != dims:
            raise ValueError("Vectores con dimensiones inconsistentes")
        for i, value in enumerate(vector):
            acc[i] += float(value)
    return [value / len(vectors) for value in acc]


def _cosine_similarity(a: list[float], b: list[float]) -> float:
    if len(a) != len(b) or not a:
        return -1.0
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    if norm_a == 0.0 or norm_b == 0.0:
        return -1.0
    return dot / (norm_a * norm_b)
