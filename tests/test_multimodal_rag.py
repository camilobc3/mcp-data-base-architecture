import unittest
from unittest.mock import MagicMock

from business.multimodal_rag_service import MultimodalRAGService
from business.rag_contracts import GeneratedRAGAnswer
from models.dto.busqueda_vectorial.documento_resultado_hibrido_dto import (
    DocumentoResultadoHibridoDTO,
)
from models.dto.busqueda_vectorial.imagen_resultado_dto import (
    ImagenResultadoBusquedaDTO,
)


def document_result(document_id=3, chunk_id="DOC-1-SEM-001", score=0.91):
    return DocumentoResultadoHibridoDTO(
        documento_id=document_id,
        doc_id="DOC-1",
        chunk_id=chunk_id,
        titulo_seccion="Sistema de frenos",
        tipo_documento="manual",
        modalidad="BUS",
        estrategia_chunking="semantic",
        tipo_dano_relacionado="frenos",
        vehiculo_id=9,
        estacion_id=None,
        contenido_chunk="Revisar el sistema de frenos cada 10.000 km.",
        score_vectorial=0.91,
        posicion_vectorial=1,
        score_textual=2.4,
        posicion_textual=2,
        score_hibrido=score,
    )


def image_result():
    return ImagenResultadoBusquedaDTO(
        imagen_id=7,
        codigo_imagen="IMG-7",
        titulo="Desgaste en freno",
        descripcion="Pastilla de freno con desgaste visible.",
        url_storage="https://images.example/brake.png",
        mime_type="image/png",
        etiquetas=["frenos", "desgaste"],
        metadata={
            "modalidad": "BUS",
            "tipo_dano": "frenos",
            "vehiculo_id": 9,
            "mantenimiento_id": 2,
            "estacion_id": None,
        },
        score_similitud=0.84,
    )


class MultimodalRAGServiceTest(unittest.TestCase):
    def setUp(self):
        self.search = MagicMock()
        self.generator = MagicMock()
        self.service = MultimodalRAGService(
            vector_search_service=self.search,
            generator=self.generator,
        )

    def test_retrieves_both_modalities_and_returns_only_cited_sources(self):
        document = document_result(score=0.032)
        image = image_result()
        self.search.buscar_documentos_hibrida.return_value = [document]
        self.search.buscar_imagenes_por_texto.return_value = [image]
        self.generator.generate.return_value = GeneratedRAGAnswer(
            answer="El manual recomienda revisar los frenos [D1]. La imagen muestra desgaste [I1].",
            citations=("D1", "I1"),
            sufficient_evidence=True,
        )

        result = self.service.responder(
            "¿Qué se observa en los frenos?",
            limit_documentos=4,
            limit_imagenes=2,
            estrategia_chunking="semantic",
        )

        self.search.buscar_documentos_hibrida.assert_called_once_with(
            "¿Qué se observa en los frenos?",
            limit=4,
            estrategia_chunking="semantic",
        )
        self.search.buscar_imagenes_por_texto.assert_called_once_with(
            "¿Qué se observa en los frenos?",
            limit=2,
        )
        evidence = self.generator.generate.call_args.args[1]
        self.assertEqual([item.reference for item in evidence], ["D1", "I1"])
        self.assertEqual(evidence[0].score, 0.032)
        self.assertIsNone(evidence[0].image_url)
        self.assertEqual(evidence[1].image_url, image.url_storage)
        self.assertTrue(result.evidencia_suficiente)
        self.assertEqual(result.respuesta, self.generator.generate.return_value.answer)
        self.assertEqual([source.referencia for source in result.fuentes], ["D1", "I1"])

    def test_zero_image_limit_skips_image_retrieval(self):
        self.search.buscar_documentos_hibrida.return_value = [document_result()]
        self.generator.generate.return_value = GeneratedRAGAnswer(
            answer="Respuesta [D1].",
            citations=("D1",),
            sufficient_evidence=True,
        )

        self.service.responder("¿Qué recomienda el manual?", limit_imagenes=0)

        self.search.buscar_imagenes_por_texto.assert_not_called()
        self.assertEqual(
            [item.reference for item in self.generator.generate.call_args.args[1]],
            ["D1"],
        )

    def test_rag_preserves_all_retrieved_chunks_and_forwards_metadata_filters(self):
        first = document_result(document_id=3, chunk_id="DOC-1-SEM-001")
        second = document_result(document_id=4, chunk_id="DOC-2-SEM-001", score=0.72)
        self.search.buscar_documentos_hibrida.return_value = [first, second]
        self.search.buscar_imagenes_por_texto.return_value = []
        self.generator.generate.return_value = GeneratedRAGAnswer(
            answer="Respuesta basada en D1.",
            citations=("D1",),
            sufficient_evidence=True,
        )

        execution = self.service.responder_con_evidencia(
            "¿Qué recomienda el manual?",
            limit_imagenes=0,
            estrategia_chunking="semantic",
            modalidad="bus",
            tipo_documento="manual_tecnico",
        )

        self.search.buscar_documentos_hibrida.assert_called_once_with(
            "¿Qué recomienda el manual?",
            limit=5,
            estrategia_chunking="semantic",
            modalidad="bus",
            tipo_documento="manual_tecnico",
        )
        self.assertEqual(execution.documentos_recuperados, [first, second])
        self.assertEqual(len(execution.respuesta.fuentes), 1)

    def test_no_evidence_returns_abstention_without_calling_generator(self):
        self.search.buscar_documentos_hibrida.return_value = []
        self.search.buscar_imagenes_por_texto.return_value = []

        result = self.service.responder("¿Cuál es el estado de los frenos?")

        self.generator.generate.assert_not_called()
        self.assertFalse(result.evidencia_suficiente)
        self.assertEqual(result.fuentes, [])
        self.assertIn("No encontré evidencia", result.respuesta)

    def test_discards_uncited_claims_when_evidence_is_insufficient(self):
        self.search.buscar_documentos_hibrida.return_value = [document_result()]
        self.search.buscar_imagenes_por_texto.return_value = []
        self.generator.generate.return_value = GeneratedRAGAnswer(
            answer=(
                "D1 indica revisar los frenos, pero D2 no es relevante "
                "para la pregunta."
            ),
            citations=(),
            sufficient_evidence=False,
        )

        result = self.service.responder(
            "¿Qué recomendaciones de mantenimiento aparecen?",
            limit_imagenes=0,
        )

        self.assertEqual(
            result.respuesta,
            "La evidencia recuperada no es suficiente para responder.",
        )
        self.assertFalse(result.evidencia_suficiente)
        self.assertEqual(result.fuentes, [])

    def test_rejects_citations_not_in_retrieved_evidence(self):
        self.search.buscar_documentos_hibrida.return_value = [document_result()]
        self.search.buscar_imagenes_por_texto.return_value = []
        self.generator.generate.return_value = GeneratedRAGAnswer(
            answer="Respuesta [I9].",
            citations=("I9",),
            sufficient_evidence=True,
        )

        with self.assertRaisesRegex(ValueError, "fuente recuperada"):
            self.service.responder("Pregunta")

    def test_rejects_blank_question_before_retrieval(self):
        with self.assertRaisesRegex(ValueError, "no vacío"):
            self.service.responder("  ")
        self.search.buscar_documentos_hibrida.assert_not_called()
        self.search.buscar_imagenes_por_texto.assert_not_called()

    def test_rejects_overlong_question_before_retrieval(self):
        with self.assertRaisesRegex(ValueError, "no puede superar"):
            self.service.responder("x" * 4001)
        self.search.buscar_documentos_hibrida.assert_not_called()


if __name__ == "__main__":
    unittest.main()
