import unittest
import sys
from types import SimpleNamespace
from unittest.mock import patch

from scripts.vectorial import ejecutar_benchmark_rag
from scripts.vectorial.ejecutar_benchmark_rag import _load_cases, _topic_is_present


class BenchmarkCasesTest(unittest.TestCase):
    def test_loads_ten_cases_and_keeps_cp09_independent_of_vigency_field(self):
        cases = _load_cases()

        self.assertEqual([case.codigo for case in cases], [f"CP-{index:02}" for index in range(1, 11)])
        self.assertEqual(cases[8].modalidad, "bus")
        self.assertIn(
            "no depende de un campo de vigencia",
            cases[8].criterio_evaluacion.casefold(),
        )

    def test_absence_checks_match_cable_topics_with_or_without_accents(self):
        self.assertTrue(_topic_is_present(
            "climatizacion_cabina_cable_aereo",
            "Reemplazo de climatización de cabina del teleférico.",
        ))
        self.assertTrue(_topic_is_present(
            "sismo_estacion_cable_aereo",
            "Protocolo por sismo en la estación del cable aéreo.",
        ))
        self.assertFalse(_topic_is_present(
            "sismo_estacion_cable_aereo",
            "Protocolo ante un sismo en una estación de metro.",
        ))

    def test_resume_skips_saved_evaluation_without_calling_rag(self):
        existing_consulta_id = 1
        existing_strategy = "sentence_aware"

        with (
            patch.object(sys, "argv", [
                "ejecutar_benchmark_rag",
                "--apply",
                "--run-id",
                "resume-run",
            ]),
            patch.object(ejecutar_benchmark_rag, "load_dotenv"),
            patch.object(ejecutar_benchmark_rag, "_verify_absent_topics", return_value=4095),
            patch("business.consulta_registro_service.ConsultaRegistroService") as consulta_class,
            patch("business.evaluacion_service.EvaluacionService") as evaluacion_class,
            patch("data.consulta_repository.ConsultaRepository"),
            patch("data.evaluacion_repository.EvaluacionRepository"),
            patch("business.multimodal_rag_service.MultimodalRAGService") as rag_class,
        ):
            consulta_service = consulta_class.return_value
            consulta_service.registrar_caso_benchmark.side_effect = (
                lambda **values: int(values["codigo"][-2:])
            )
            evaluacion_service = evaluacion_class.return_value
            evaluacion_service.obtener_id_ejecucion_existente.side_effect = (
                lambda *, consulta_id, estrategia_chunking, run_id: (
                    95
                    if consulta_id == existing_consulta_id
                    and estrategia_chunking == existing_strategy
                    and run_id == "resume-run"
                    else None
                )
            )
            rag_service = rag_class.return_value
            rag_service.responder_con_evidencia.return_value = SimpleNamespace(
                documentos_recuperados=[],
                respuesta=SimpleNamespace(
                    respuesta="Sin evidencia.",
                    evidencia_suficiente=False,
                ),
            )

            ejecutar_benchmark_rag.main()

        self.assertEqual(rag_service.responder_con_evidencia.call_count, 19)
        self.assertEqual(evaluacion_service.registrar_ejecucion.call_count, 19)


if __name__ == "__main__":
    unittest.main()
