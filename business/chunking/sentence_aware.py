from __future__ import annotations

from business.chunking.base import ChunkingStrategy
from business.chunking.contracts import ChunkDraft
from business.chunking.markdown_sections import extract_h2_sections
from business.chunking.text_utils import split_sentences
from models.entity.documento_original_entity import DocumentoOriginalEntity


class SentenceAwareChunkingStrategy:
    name = "sentence_aware"

    def __init__(self, max_sentences: int = 5, overlap_sentences: int = 1):
        if max_sentences < 1:
            raise ValueError("max_sentences debe ser >= 1")
        if overlap_sentences < 0:
            raise ValueError("overlap_sentences debe ser >= 0")
        if overlap_sentences >= max_sentences:
            raise ValueError("overlap_sentences debe ser menor que max_sentences")
        self.max_sentences = max_sentences
        self.overlap_sentences = overlap_sentences

    def chunk(self, document: DocumentoOriginalEntity) -> list[ChunkDraft]:
        sections = extract_h2_sections(document.contenido_completo)
        drafts: list[ChunkDraft] = []
        orden = 1
        for section in sections:
            sentences = split_sentences(section.contenido)
            if not sentences:
                continue
            start = 0
            while start < len(sentences):
                end = min(start + self.max_sentences, len(sentences))
                chunk_sentences = sentences[start:end]
                content = " ".join(chunk_sentences).strip()
                if content:
                    drafts.append(
                        ChunkDraft(
                            doc_id=document.doc_id,
                            orden_chunk=orden,
                            titulo_seccion=section.titulo_seccion,
                            tipo_documento=document.tipo_documento,
                            modalidad=document.modalidad,
                            estrategia_chunking=self.name,
                            modelo_embedding="all-MiniLM-L6-v2",
                            tipo_dano_relacionado=None,
                            vehiculo_id=None,
                            estacion_id=None,
                            contenido_chunk=content,
                        )
                    )
                    orden += 1
                if end == len(sentences):
                    break
                start = max(end - self.overlap_sentences, start + 1)
        return drafts
