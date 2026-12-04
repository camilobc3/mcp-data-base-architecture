from __future__ import annotations

import argparse
import json
import os
import unicodedata
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

from data.documento_chunk_repository import DocumentoChunkRepository
from data.documento_original_repository import DocumentoOriginalRepository


@dataclass(frozen=True)
class BenchmarkCase:
    codigo: str
    pregunta: str
    involucra: list[str]
    caso_uso: str
    criterio_evaluacion: str
    modalidad: str | None
    tipo_documento: str
    comportamiento_esperado: str | None
    absence_check: str | None


def _load_cases() -> list[BenchmarkCase]:
    path = Path(__file__).with_name("benchmark_cp_cases.json")
    with path.open(encoding="utf-8") as source:
        raw: Any = json.load(source)
    if not isinstance(raw, list) or len(raw) != 10:
        raise ValueError("El archivo benchmark_cp_cases.json debe contener 10 casos.")

    cases: list[BenchmarkCase] = []
    for index, value in enumerate(raw, start=1):
        if not isinstance(value, dict):
            raise ValueError(f"El caso {index} debe ser un objeto JSON.")
        expected_code = f"CP-{index:02}"
        if value.get("codigo") != expected_code:
            raise ValueError(f"Se esperaba {expected_code} en la posición {index}.")
        for field in ("pregunta", "caso_uso", "criterio_evaluacion", "tipo_documento"):
            if not isinstance(value.get(field), str) or not value[field].strip():
                raise ValueError(f"{expected_code}: {field} debe ser texto no vacío.")
        involves = value.get("involucra")
        if not isinstance(involves, list) or any(not isinstance(item, str) for item in involves):
            raise ValueError(f"{expected_code}: involucra debe ser una lista de textos.")
        modality = value.get("modalidad")
        if modality is not None and not isinstance(modality, str):
            raise ValueError(f"{expected_code}: modalidad debe ser texto o null.")
        expected = value.get("comportamiento_esperado")
        absence_check = value.get("absence_check")
        if expected is not None and not isinstance(expected, str):
            raise ValueError(f"{expected_code}: comportamiento_esperado debe ser texto o null.")
        if absence_check is not None and not isinstance(absence_check, str):
            raise ValueError(f"{expected_code}: absence_check debe ser texto o null.")
        cases.append(BenchmarkCase(
            codigo=expected_code,
            pregunta=value["pregunta"],
            involucra=involves,
            caso_uso=value["caso_uso"],
            criterio_evaluacion=value["criterio_evaluacion"],
            modalidad=modality,
            tipo_documento=value["tipo_documento"],
            comportamiento_esperado=expected,
            absence_check=absence_check,
        ))
    return cases


def _normalize(text: str) -> str:
    decomposed = unicodedata.normalize("NFD", text.casefold())
    return "".join(char for char in decomposed if unicodedata.category(char) != "Mn")


def _topic_is_present(check: str, text: str) -> bool:
    normalized = _normalize(text)
    has_cable_context = "cable aereo" in normalized or "teleferico" in normalized
    if check == "climatizacion_cabina_cable_aereo":
        has_hvac = "climatizacion" in normalized or "aire acondicionado" in normalized
        return has_hvac and "cabina" in normalized and has_cable_context
    if check == "sismo_estacion_cable_aereo":
        has_seismic_event = "sismo" in normalized or "terremoto" in normalized
        return has_seismic_event and "estacion" in normalized and has_cable_context
    raise ValueError(f"Verificación de ausencia no reconocida: {check}")


def _verify_absent_topics(
    originals_repository: DocumentoOriginalRepository,
    chunks_repository: DocumentoChunkRepository,
    cases: list[BenchmarkCase],
) -> int:
    checked_cases = [case for case in cases if case.absence_check is not None]
    if not checked_cases:
        return 0

    documents_scanned = 0
    for label, fetch_page, title_key, content_key in (
        (
            "chunks",
            chunks_repository.listar_contenido_para_verificacion,
            "titulo_seccion",
            "contenido_chunk",
        ),
        (
            "documentos originales",
            originals_repository.findAll,
            "titulo",
            "contenido_completo",
        ),
    ):
        offset = 0
        while True:
            page = fetch_page(limit=1000, offset=offset)
            if not page and offset == 0 and label == "chunks":
                raise RuntimeError("No hay chunks para verificar y ejecutar el benchmark.")
            for document in page:
                documents_scanned += 1
                text = f"{document.get(title_key, '')}\n{document.get(content_key, '')}"
                for case in checked_cases:
                    if _topic_is_present(case.absence_check or "", text):
                        identifier = document.get("doc_id", document.get("_id"))
                        raise ValueError(
                            f"{case.codigo}: el tema ya aparece en {label} "
                            f"({identifier}). Sustituye este caso por otro tema ausente "
                            "antes de ejecutar el benchmark."
                        )
            if len(page) < 1000:
                break
            offset += len(page)
    return documents_scanned


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Compara RAG textual con estrategias sentence_aware y semantic."
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Inserta casos faltantes y ejecuta las 20 evaluaciones en MongoDB.",
    )
    parser.add_argument(
        "--run-id",
        help="ID de ejecución para reanudar idempotentemente una corrida interrumpida.",
    )
    args = parser.parse_args()

    load_dotenv()
    cases = _load_cases()
    case_ids = [case.codigo for case in cases]
    if len(set(case_ids)) != 10:
        raise ValueError("Los códigos CP-01..CP-10 deben ser únicos.")

    absence_documents = _verify_absent_topics(
        DocumentoOriginalRepository(),
        DocumentoChunkRepository(),
        cases,
    )
    print(f"Casos cargados: {len(cases)}; documentos revisados: {absence_documents}.")
    if not args.apply:
        print("Preflight completado sin escrituras. Usa --apply para ejecutar la carga y evaluación.")
        return

    from business.consulta_registro_service import ConsultaRegistroService
    from business.evaluacion_service import EvaluacionService
    from data.consulta_repository import ConsultaRepository
    from data.evaluacion_repository import EvaluacionRepository
    from business.multimodal_rag_service import MultimodalRAGService

    consulta_service = ConsultaRegistroService(ConsultaRepository())
    evaluacion_service = EvaluacionService(EvaluacionRepository())
    rag_service = MultimodalRAGService()
    run_id = args.run_id or uuid.uuid4().hex
    print(f"run_id={run_id}")

    consulta_ids: dict[str, int] = {}
    for case in cases:
        consulta_ids[case.codigo] = consulta_service.registrar_caso_benchmark(
            codigo=case.codigo,
            pregunta=case.pregunta,
            caso_uso=case.caso_uso,
            involucra=case.involucra,
            criterio_evaluacion=case.criterio_evaluacion,
            modalidad=case.modalidad,
            tipo_documento=case.tipo_documento,
            comportamiento_esperado=case.comportamiento_esperado,
        )

    strategy_names = ("sentence_aware", "semantic")
    model_name = os.getenv("GROQ_MODEL", "qwen/qwen3.8-27b")
    for case in cases:
        for strategy in strategy_names:
            existing_id = evaluacion_service.obtener_id_ejecucion_existente(
                consulta_id=consulta_ids[case.codigo],
                estrategia_chunking=strategy,
                run_id=run_id,
            )
            if existing_id is not None:
                print(
                    f"{case.codigo} {strategy}: ya completada; "
                    f"evaluacion_id={existing_id}; se omite."
                )
                continue

            execution = rag_service.responder_con_evidencia(
                case.pregunta,
                limit_documentos=5,
                limit_imagenes=0,
                estrategia_chunking=strategy,
                modalidad=case.modalidad,
                tipo_documento=case.tipo_documento,
            )
            evaluation_id = evaluacion_service.registrar_ejecucion(
                consulta_id=consulta_ids[case.codigo],
                estrategia_chunking=strategy,
                run_id=run_id,
                resultados=execution.documentos_recuperados,
                respuesta_generada=execution.respuesta.respuesta,
                evidencia_suficiente=execution.respuesta.evidencia_suficiente,
                modelo_respuesta=model_name,
            )
            print(
                f"{case.codigo} {strategy}: {len(execution.documentos_recuperados)} chunks; "
                f"evaluacion_id={evaluation_id}; "
                f"evidencia_suficiente={execution.respuesta.evidencia_suficiente}"
            )

    print(f"Benchmark completado: {len(cases) * len(strategy_names)} evaluaciones.")


if __name__ == "__main__":
    main()
