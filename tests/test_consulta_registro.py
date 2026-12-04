import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock

from business.consulta_registro_service import ConsultaRegistroService
from business.evaluacion_service import EvaluacionService
from models.dto.busqueda_vectorial.documento_resultado_dto import DocumentoResultadoBusquedaDTO
from models.dto.busqueda_vectorial.documento_resultado_hibrido_dto import (
    DocumentoResultadoHibridoDTO,
)
from models.dto.busqueda_vectorial.documento_resultado_hibrido_dto import (
    DocumentoResultadoHibridoDTO,
)


class MemoryConsultaRepository:
    def __init__(self):
        self.collection = SimpleNamespace(name="consultas")
        self.documents = []

    def create(self, document):
        self.documents.append(document)
        return document

    def findByCaseCode(self, case_code):
        return next(
            (
                document
                for document in self.documents
                if document.get("caso_prueba", {}).get("codigo") == case_code
            ),
            None,
        )


class MemoryEvaluacionRepository:
    def __init__(self):
        self.collection = SimpleNamespace(name="evaluaciones")
        self.documents = []

    def findByRun(self, *, consulta_id, estrategia_chunking, run_id, tipo_busqueda):
        return next(
            (
                document
                for document in self.documents
                if document["consulta_id"] == consulta_id
                and document["estrategia_chunking"] == estrategia_chunking
                and document["run_id"] == run_id
                and document["tipo_busqueda"] == tipo_busqueda
            ),
            None,
        )

    def create(self, document):
        self.documents.append(document)
        return document

    def save(self, document):
        for index, current in enumerate(self.documents):
            if current["_id"] == document["_id"]:
                self.documents[index] = document
                break
        return document


def vector_result():
    return DocumentoResultadoBusquedaDTO(
        documento_id=17,
        doc_id="DOC-17",
        chunk_id="DOC-17-SEM-002",
        titulo_seccion="Frenos",
        tipo_documento="manual_tecnico",
        modalidad="bus",
        estrategia_chunking="semantic",
        tipo_dano_relacionado=None,
        vehiculo_id=8,
        estacion_id=None,
        contenido_chunk="Inspeccionar el sistema de frenos.",
        score_similitud=0.91,
    )


class ConsultaRegistroServiceTest(unittest.TestCase):
    def setUp(self):
        self.repository = MemoryConsultaRepository()
        self.counter = MagicMock()
        self.counter.obtenerSiguienteId.return_value = 81
        self.service = ConsultaRegistroService(self.repository, self.counter)

    def test_records_benchmark_cases_without_overwriting_existing_data(self):
        parameters = {
            "codigo": "CP-01",
            "pregunta": "¿Qué indica el manual?",
            "caso_uso": "CU-19",
            "involucra": ["manual"],
            "criterio_evaluacion": "Cobertura del tema.",
            "modalidad": "bus",
            "tipo_documento": "manual_tecnico",
        }

        first_id = self.service.registrar_caso_benchmark(**parameters)
        second_id = self.service.registrar_caso_benchmark(**parameters)

        self.assertEqual((first_id, second_id), (81, 81))
        self.assertEqual(len(self.repository.documents), 1)
        saved = self.repository.documents[0]
        self.assertEqual(saved["estado"], "PENDIENTE_EVALUACION")
        self.assertIsNone(saved["caso_prueba"]["ground_truth"])
        self.counter.obtenerSiguienteId.assert_called_once_with("consultas")

    def test_records_hybrid_scores_and_each_ranking_in_consulta(self):
        hybrid = DocumentoResultadoHibridoDTO(
            documento_id=18,
            doc_id="DOC-18",
            chunk_id="DOC-18-SENT-001",
            titulo_seccion="Frenos",
            tipo_documento="protocolo_emergencia",
            modalidad="bus",
            estrategia_chunking="sentence_aware",
            tipo_dano_relacionado=None,
            vehiculo_id=8,
            estacion_id=None,
            contenido_chunk="Detener el vehículo y avisar al centro de control.",
            score_vectorial=0.83,
            posicion_vectorial=2,
            score_textual=7.1,
            posicion_textual=1,
            score_hibrido=0.032,
        )

        self.service.registrar_busqueda_documental(
            tipo_consulta="HIBRIDA",
            herramienta="buscar_documentos_hibrida",
            pregunta="Falla de frenos",
            parametros={"limit": 1},
            estrategia_chunking="sentence_aware",
            resultados=[hybrid],
        )

        saved = self.repository.documents[0]
        result = saved["ejecuciones"][0]["resultados"][0]
        self.assertEqual(result["ranking"], 1)
        self.assertEqual(result["score_similitud"], 0.032)
        self.assertEqual(result["score_vectorial"], 0.83)
        self.assertEqual(result["posicion_vectorial"], 2)
        self.assertEqual(result["score_textual"], 7.1)
        self.assertEqual(result["posicion_textual"], 1)
        self.assertEqual(result["score_hibrido"], 0.032)


class EvaluacionServiceTest(unittest.TestCase):
    def test_persists_vector_search_without_generated_answer_as_vectorial(self):
        repository = MemoryEvaluacionRepository()
        counter = MagicMock()
        counter.obtenerSiguienteId.return_value = 97
        service = EvaluacionService(repository, counter)

        evaluation_id = service.registrar_ejecucion(
            consulta_id=82,
            estrategia_chunking="semantic",
            run_id="vector-search-run",
            resultados=[vector_result()],
            respuesta_generada=None,
            evidencia_suficiente=None,
            modelo_respuesta=None,
            tipo_busqueda="VECTORIAL",
        )

        saved = repository.documents[0]
        self.assertEqual(evaluation_id, 97)
        self.assertEqual(saved["tipo_busqueda"], "VECTORIAL")
        self.assertIsNone(saved["respuesta_generada"])
        self.assertIsNone(saved["evidencia_suficiente"])
        self.assertEqual(saved["resultados"][0]["score_similitud"], 0.91)
        self.assertEqual(
            service.obtener_id_ejecucion_existente(
                consulta_id=82,
                estrategia_chunking="semantic",
                run_id="vector-search-run",
                tipo_busqueda="VECTORIAL",
            ),
            evaluation_id,
        )

    def test_vector_only_evaluation_does_not_complete_hybrid_run(self):
        repository = MemoryEvaluacionRepository()
        repository.documents.append({
            "_id": 95,
            "consulta_id": 81,
            "estrategia_chunking": "semantic",
            "run_id": "benchmark-run",
            "tipo_busqueda": "RAG_VECTORIAL",
        })
        service = EvaluacionService(repository, MagicMock())

        self.assertIsNone(
            service.obtener_id_ejecucion_existente(
                consulta_id=81,
                estrategia_chunking="semantic",
                run_id="benchmark-run",
            )
        )

    def test_persists_hybrid_scores_and_ranks_for_rag_evaluation(self):
        repository = MemoryEvaluacionRepository()
        counter = MagicMock()
        counter.obtenerSiguienteId.return_value = 96
        service = EvaluacionService(repository, counter)
        hybrid = DocumentoResultadoHibridoDTO(
            documento_id=17,
            doc_id="DOC-17",
            chunk_id="DOC-17-SENT-002",
            titulo_seccion="Frenos",
            tipo_documento="protocolo_emergencia",
            modalidad="bus",
            estrategia_chunking="sentence_aware",
            tipo_dano_relacionado=None,
            vehiculo_id=8,
            estacion_id=None,
            contenido_chunk="Detener el bus en un lugar seguro.",
            score_vectorial=0.87,
            posicion_vectorial=2,
            score_textual=4.2,
            posicion_textual=1,
            score_hibrido=0.032,
        )

        service.registrar_ejecucion(
            consulta_id=81,
            estrategia_chunking="sentence_aware",
            run_id="hybrid-run",
            resultados=[hybrid],
            respuesta_generada="Detener el bus [D1].",
            evidencia_suficiente=True,
            modelo_respuesta="model-test",
        )

        saved = repository.documents[0]
        result = saved["resultados"][0]
        self.assertEqual(saved["tipo_busqueda"], "RAG_HIBRIDA")
        self.assertEqual(result["score_similitud"], 0.032)
        self.assertEqual(result["score_vectorial"], 0.87)
        self.assertEqual(result["posicion_vectorial"], 2)
        self.assertEqual(result["score_textual"], 4.2)
        self.assertEqual(result["posicion_textual"], 1)
        self.assertEqual(result["score_hibrido"], 0.032)

    def test_finds_saved_evaluation_for_resume(self):
        repository = MemoryEvaluacionRepository()
        counter = MagicMock()
        counter.obtenerSiguienteId.return_value = 95
        service = EvaluacionService(repository, counter)
        parameters = {
            "consulta_id": 81,
            "estrategia_chunking": "semantic",
            "run_id": "benchmark-run",
            "resultados": [vector_result()],
            "respuesta_generada": "Revisar el sistema.",
            "evidencia_suficiente": True,
            "modelo_respuesta": "model-test",
        }

        evaluation_id = service.registrar_ejecucion(**parameters)

        self.assertEqual(
            service.obtener_id_ejecucion_existente(
                consulta_id=81,
                estrategia_chunking="semantic",
                run_id="benchmark-run",
            ),
            evaluation_id,
        )
        self.assertIsNone(
            service.obtener_id_ejecucion_existente(
                consulta_id=81,
                estrategia_chunking="sentence_aware",
                run_id="benchmark-run",
            )
        )

    def test_persists_ranked_chunks_and_resumes_same_run_without_duplicates(self):
        repository = MemoryEvaluacionRepository()
        counter = MagicMock()
        counter.obtenerSiguienteId.return_value = 95
        service = EvaluacionService(repository, counter)
        parameters = {
            "consulta_id": 81,
            "estrategia_chunking": "semantic",
            "run_id": "benchmark-run",
            "resultados": [vector_result()],
            "respuesta_generada": "Revisar el sistema.",
            "evidencia_suficiente": True,
            "modelo_respuesta": "model-test",
        }

        first_id = service.registrar_ejecucion(**parameters)
        parameters["respuesta_generada"] = "Respuesta reanudada."
        second_id = service.registrar_ejecucion(**parameters)

        self.assertEqual((first_id, second_id), (95, 95))
        self.assertEqual(len(repository.documents), 1)
        saved = repository.documents[0]
        self.assertEqual(saved["resultados"][0]["ranking"], 1)
        self.assertEqual(saved["resultados"][0]["score_similitud"], 0.91)
        self.assertEqual(saved["resultados"][0]["chunk_ref"]["chunk_id"], "DOC-17-SEM-002")
        self.assertEqual(saved["respuesta_generada"], "Respuesta reanudada.")
        self.assertIsNone(saved["metricas"])
        counter.obtenerSiguienteId.assert_called_once_with("evaluaciones")


if __name__ == "__main__":
    unittest.main()
