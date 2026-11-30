from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

from business._service_utils import contador_para
from business.chunking.service import ChunkingService
from business.chunking.validation import validate_raw_documents, validate_raw_images
from business.embeddings.clip_embedder import ClipMultimodalEmbedder
from business.embeddings.sentence_transformer import SentenceTransformerTextEmbedder
from data.documento_chunk_repository import DocumentoChunkRepository
from data.documento_original_repository import DocumentoOriginalRepository
from data.entity_document import to_document
from data.imagen_repository import ImagenRepository
from models.entity.documento_chunk_entity import DocumentoChunkEntity


def load_json(path: str | Path) -> Any:
    with Path(path).open("r", encoding="utf-8-sig") as fh:
        return json.load(fh)


def build_chunk_entity(draft, entity_id: int, embedding: list[float]) -> DocumentoChunkEntity:
    return DocumentoChunkEntity(
        _id=entity_id,
        chunk_id=draft.chunk_id if hasattr(draft, "chunk_id") else f"{draft.doc_id}-CHK-{draft.orden_chunk:03d}",
        doc_id=draft.doc_id,
        orden_chunk=draft.orden_chunk,
        titulo_seccion=draft.titulo_seccion,
        tipo_documento=draft.tipo_documento,
        modalidad=draft.modalidad,
        estrategia_chunking=draft.estrategia_chunking,
        modelo_embedding=draft.modelo_embedding,
        tipo_dano_relacionado=draft.tipo_dano_relacionado,
        vehiculo_id=draft.vehiculo_id,
        estacion_id=draft.estacion_id,
        contenido_chunk=draft.contenido_chunk,
        embedding=embedding,
    )


def make_chunk_id(doc_id: str, strategy: str, orden: int) -> str:
    prefix = {
        "sentence_aware": "SENT",
        "semantic": "SEM",
        "fixed": "FIX",
    }.get(strategy, strategy[:3].upper())
    return f"{doc_id}-{prefix}-{orden:03d}"


def ingest_documents(
    raw_documents: list[dict[str, Any]],
    *,
    strategy: str,
    doc_repo: DocumentoOriginalRepository,
    chunk_repo: DocumentoChunkRepository,
    text_embedder: SentenceTransformerTextEmbedder | None = None,
    semantic_threshold: float = 0.8,
    replace: bool = False,
) -> dict[str, int]:
    docs = validate_raw_documents(raw_documents)
    text_embedder = text_embedder or SentenceTransformerTextEmbedder()
    chunking = ChunkingService()
    chunking.use_strategy(strategy, text_embedder=text_embedder, similarity_threshold=semantic_threshold)
    doc_counter = contador_para(doc_repo)
    chunk_counter = contador_para(chunk_repo)

    created_docs = created_chunks = skipped_docs = skipped_chunks = 0
    for doc in docs:
        existing_doc = doc_repo.collection.find_one({"doc_id": doc.doc_id}, {"_id": 1})
        if existing_doc and not replace:
            skipped_docs += 1
        else:
            doc._id = existing_doc["_id"] if existing_doc else doc_counter.obtenerSiguienteId(doc_repo.collection.name)
            if existing_doc:
                doc_repo.update(doc._id, to_document(doc))
            else:
                doc_repo.create(to_document(doc))
            created_docs += 1

        drafts = chunking.chunk_document(doc)
        for draft in drafts:
            draft.modelo_embedding = text_embedder.model_name
            draft.chunk_id = make_chunk_id(doc.doc_id, draft.estrategia_chunking, draft.orden_chunk)
        if not drafts:
            continue
        embeddings = text_embedder.embed_texts([d.contenido_chunk for d in drafts])
        for draft, embedding in zip(drafts, embeddings, strict=True):
            existing_chunk = chunk_repo.collection.find_one({"chunk_id": draft.chunk_id}, {"_id": 1})
            if existing_chunk and not replace:
                skipped_chunks += 1
                continue
            entity_id = existing_chunk["_id"] if existing_chunk else chunk_counter.obtenerSiguienteId(chunk_repo.collection.name)
            entity = build_chunk_entity(draft, entity_id, embedding)
            payload = to_document(entity)
            if existing_chunk:
                chunk_repo.update(entity_id, payload)
            else:
                chunk_repo.create(payload)
            created_chunks += 1

    return {
        "documents_processed": len(docs),
        "documents_created_or_updated": created_docs,
        "documents_skipped": skipped_docs,
        "chunks_created_or_updated": created_chunks,
        "chunks_skipped": skipped_chunks,
    }


def ingest_images(
    raw_images: list[dict[str, Any]],
    *,
    image_repo: ImagenRepository,
    clip_embedder: ClipMultimodalEmbedder | None = None,
    replace: bool = False,
) -> dict[str, int]:
    images = validate_raw_images(raw_images)
    clip_embedder = clip_embedder or ClipMultimodalEmbedder()
    image_counter = contador_para(image_repo)
    created = skipped = 0
    captions = [img.descripcion for img in images]
    sources = [img.url_storage for img in images]
    text_vectors = clip_embedder.embed_captions(captions)
    image_vectors = clip_embedder.embed_images(sources)
    for img, text_vec, img_vec in zip(images, text_vectors, image_vectors, strict=True):
        existing = image_repo.collection.find_one({"codigo_imagen": img.codigo_imagen}, {"_id": 1})
        if existing and not replace:
            skipped += 1
            continue
        img._id = existing["_id"] if existing else image_counter.obtenerSiguienteId(image_repo.collection.name)
        img.embedding_texto = text_vec
        img.embedding_imagen = img_vec
        payload = to_document(img)
        if existing:
            image_repo.update(img._id, payload)
        else:
            image_repo.create(payload)
        created += 1
    return {"images_processed": len(images), "images_created_or_updated": created, "images_skipped": skipped}


def main() -> int:
    parser = argparse.ArgumentParser(description="Carga/validación de dataset vectorial TransMasivo")
    parser.add_argument("--documents", default="raw_documents.json")
    parser.add_argument("--images", default="raw_images.json")
    parser.add_argument("--strategy", choices=["sentence_aware", "semantic", "all"], default="all")
    parser.add_argument("--semantic-threshold", type=float, default=0.8)
    parser.add_argument("--validate-only", action="store_true")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--replace", action="store_true")
    parser.add_argument("--images-only", action="store_true")
    args = parser.parse_args()

    load_dotenv()
    if args.images_only:
        raw_images = load_json(args.images)
        validate_raw_images(raw_images)
        print(f"Validación OK: {len(raw_images)} imágenes")
        if args.validate_only or not args.apply:
            print("Ejecución sin escritura. Usa --apply para cargar a MongoDB.")
            return 0
        summary = ingest_images(
            raw_images,
            image_repo=ImagenRepository(),
            replace=args.replace,
        )
        print(json.dumps({"images": summary}, ensure_ascii=False, indent=2))
        return 0

    raw_docs = load_json(args.documents)
    raw_images = load_json(args.images)
    validate_raw_documents(raw_docs)
    validate_raw_images(raw_images)
    print(f"Validación OK: {len(raw_docs)} documentos, {len(raw_images)} imágenes")

    if args.validate_only or not args.apply:
        print("Ejecución sin escritura. Usa --apply para cargar a MongoDB.")
        return 0

    strategies = ["sentence_aware", "semantic"] if args.strategy == "all" else [args.strategy]
    doc_repo = DocumentoOriginalRepository()
    chunk_repo = DocumentoChunkRepository()
    img_repo = ImagenRepository()
    text_embedder = SentenceTransformerTextEmbedder()

    summary: dict[str, Any] = {"strategies": {}}
    for strategy in strategies:
        summary["strategies"][strategy] = ingest_documents(
            raw_docs,
            strategy=strategy,
            doc_repo=doc_repo,
            chunk_repo=chunk_repo,
            text_embedder=text_embedder,
            semantic_threshold=args.semantic_threshold,
            replace=args.replace,
        )
    summary["images"] = ingest_images(raw_images, image_repo=img_repo, replace=args.replace)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
