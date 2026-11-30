from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

from data.entity_document import from_document
from models.entity.documento_original_entity import DocumentoOriginalEntity
from models.entity.embebidos.imagen_metadata import ImagenMetadata
from models.entity.imagen_entity import ImagenEntity


REQUIRED_DOC_FIELDS = {
    "doc_id", "titulo", "tipo_documento", "modalidad", "version",
    "fecha_publicacion", "url_fuente", "contenido_completo",
}
REQUIRED_IMAGE_FIELDS = {
    "codigo_imagen", "titulo", "descripcion", "url_storage", "mime_type",
    "etiquetas", "metadata",
}
REQUIRED_IMAGE_METADATA_FIELDS = {
    "modalidad", "tipo_dano", "vehiculo_id", "mantenimiento_id", "estacion_id",
}
FORBIDDEN_TOPICS = ("CP-05", "CP-10", "CLIMATIZACION CABINA CABLE AEREO", "SISMO EN ESTACION CABLE AEREO")


@dataclass(slots=True)
class ValidationReport:
    errors: list[str]

    @property
    def ok(self) -> bool:
        return not self.errors


def validate_raw_documents(documents: list[dict[str, Any]]) -> list[DocumentoOriginalEntity]:
    report = ValidationReport(errors=[])
    if not isinstance(documents, list) or len(documents) < 100:
        report.errors.append("Se requieren mínimo 100 documentos de texto")
    seen: set[str] = set()
    entities: list[DocumentoOriginalEntity] = []
    for idx, doc in enumerate(documents if isinstance(documents, list) else [], start=1):
        prefix = f"Documento[{idx}]"
        if not isinstance(doc, dict):
            report.errors.append(f"{prefix}: debe ser objeto JSON")
            continue
        missing = REQUIRED_DOC_FIELDS - set(doc.keys())
        if missing:
            report.errors.append(f"{prefix}: faltan campos {sorted(missing)}")
            continue
        doc_id = doc.get("doc_id")
        if not isinstance(doc_id, str) or not doc_id.strip():
            report.errors.append(f"{prefix}: doc_id inválido")
        elif doc_id in seen:
            report.errors.append(f"{prefix}: doc_id duplicado {doc_id}")
        else:
            seen.add(doc_id)
        content = doc.get("contenido_completo", "")
        if not isinstance(content, str) or not content.strip():
            report.errors.append(f"{prefix}: contenido_completo debe ser string no vacío")
        upper = f"{doc.get('titulo', '')} {content}".upper()
        for topic in FORBIDDEN_TOPICS:
            if topic in upper:
                report.errors.append(f"{prefix}: contiene tema prohibido {topic}")
        normalized = _normalize_document_for_entity(doc, idx)
        try:
            entities.append(from_document(DocumentoOriginalEntity, normalized))
        except Exception as exc:
            report.errors.append(f"{prefix}: no cumple contrato DocumentoOriginal: {exc}")
    if report.errors:
        raise ValueError("; ".join(report.errors))
    return entities


def validate_raw_images(images: list[dict[str, Any]]) -> list[ImagenEntity]:
    report = ValidationReport(errors=[])
    if not isinstance(images, list) or len(images) < 50:
        report.errors.append("Se requieren mínimo 50 imágenes")
    seen: set[str] = set()
    entities: list[ImagenEntity] = []
    for idx, img in enumerate(images if isinstance(images, list) else [], start=1):
        prefix = f"Imagen[{idx}]"
        if not isinstance(img, dict):
            report.errors.append(f"{prefix}: debe ser objeto JSON")
            continue
        missing = REQUIRED_IMAGE_FIELDS - set(img.keys())
        if missing:
            report.errors.append(f"{prefix}: faltan campos {sorted(missing)}")
            continue
        code = img.get("codigo_imagen")
        if not isinstance(code, str) or not code.strip():
            report.errors.append(f"{prefix}: codigo_imagen inválido")
        elif code in seen:
            report.errors.append(f"{prefix}: codigo_imagen duplicado {code}")
        else:
            seen.add(code)
        metadata = img.get("metadata")
        if not isinstance(metadata, dict):
            report.errors.append(f"{prefix}: metadata debe ser objeto")
        else:
            missing_meta = REQUIRED_IMAGE_METADATA_FIELDS - set(metadata.keys())
            if missing_meta:
                report.errors.append(f"{prefix}: metadata faltan campos {sorted(missing_meta)}")
        if not isinstance(img.get("etiquetas"), list) or not img.get("etiquetas"):
            report.errors.append(f"{prefix}: etiquetas debe ser lista no vacía")
        normalized = _normalize_image_for_entity(img, idx)
        try:
            entities.append(from_document(ImagenEntity, normalized))
        except Exception as exc:
            report.errors.append(f"{prefix}: no cumple contrato Imagen: {exc}")
    if report.errors:
        raise ValueError("; ".join(report.errors))
    return entities


def _normalize_document_for_entity(doc: dict[str, Any], idx: int) -> dict[str, Any]:
    data = dict(doc)
    data.setdefault("_id", idx)
    data["fecha_publicacion"] = _normalize_fecha_publicacion(data.get("fecha_publicacion"))
    data["url_fuente"] = _normalize_url_fuente(data.get("url_fuente"))
    return data


def _normalize_image_for_entity(img: dict[str, Any], idx: int) -> dict[str, Any]:
    data = dict(img)
    data.setdefault("_id", idx)
    # Los raw no traen embeddings; se validan después de generarlos.
    data.setdefault("embedding_imagen", [0.0] * 512)
    data.setdefault("embedding_texto", [0.0] * 512)
    meta = dict(data.get("metadata") or {})
    data["metadata"] = meta
    return data


_SENTINEL_DATE = datetime(1970, 1, 1, tzinfo=timezone.utc)


def _normalize_fecha_publicacion(value: Any) -> datetime:
    if value is None or value == "":
        return _SENTINEL_DATE
    if isinstance(value, datetime):
        dt = value if value.tzinfo else value.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)
    if isinstance(value, dict) and set(value.keys()) == {"$date"}:
        return _normalize_fecha_publicacion(value["$date"])
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return _SENTINEL_DATE
        return _parse_date(text)
    return _SENTINEL_DATE


def _normalize_url_fuente(value: Any) -> str:
    if value is None or value == "":
        return ""
    if isinstance(value, str):
        return value.strip()
    return str(value)


def _parse_date(value: str) -> datetime:
    text = value.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    dt = datetime.fromisoformat(text)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)
