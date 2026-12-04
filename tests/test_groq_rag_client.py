import json
import os
import unittest
from unittest.mock import MagicMock, patch

import httpx

from business.rag_contracts import RAGEvidence
from data.groq_rag_client import GroqRAGClient


class GroqRAGClientTest(unittest.TestCase):
    def setUp(self):
        self.client = GroqRAGClient()

    @patch.dict(os.environ, {"GROQ_API_KEY": "test-key", "GROQ_MODEL": "qwen/test-vision"})
    @patch("data.groq_rag_client.httpx.post")
    def test_sends_text_and_images_and_parses_citations(self, post):
        response = MagicMock()
        response.json.return_value = {
            "choices": [{
                "message": {
                    "content": json.dumps({
                        "respuesta": "El manual indica revisar frenos [D1].",
                        "fuentes": ["D1", "I1"],
                        "evidencia_suficiente": True,
                    })
                }
            }]
        }
        post.return_value = response
        evidence = [
            RAGEvidence(
                reference="D1",
                kind="document",
                source_id=3,
                identifier="DOC-1/DOC-1-SEM-001",
                title="Sistema de frenos",
                text="Revisar el sistema de frenos cada 10.000 km.",
                score=0.91,
            ),
            RAGEvidence(
                reference="I1",
                kind="image",
                source_id=7,
                identifier="IMG-7",
                title="Desgaste en freno",
                text="Pastilla de freno con desgaste visible.",
                score=0.84,
                image_url="https://images.example/brake.png",
                mime_type="image/png",
            ),
        ]

        with patch("data.groq_rag_client.validate_public_image_url"):
            result = self.client.generate("¿Qué se observa?", evidence)

        post.assert_called_once()
        request = post.call_args.kwargs
        self.assertEqual(
            request["headers"]["Authorization"],
            "Bearer test-key",
        )
        self.assertEqual(request["json"]["model"], "qwen/test-vision")
        self.assertEqual(request["json"]["response_format"], {"type": "json_object"})
        parts = request["json"]["messages"][1]["content"]
        image_parts = [part for part in parts if part["type"] == "image_url"]
        self.assertEqual(
            image_parts,
            [{
                "type": "image_url",
                "image_url": {"url": "https://images.example/brake.png"},
            }],
        )
        self.assertEqual(result.citations, ("D1", "I1"))
        self.assertTrue(result.sufficient_evidence)

    @patch.dict(os.environ, {}, clear=True)
    @patch("data.groq_rag_client.httpx.post")
    def test_missing_api_key_does_not_call_provider(self, post):
        with self.assertRaisesRegex(ValueError, "GROQ_API_KEY"):
            self.client.generate("Pregunta", [])
        post.assert_not_called()

    @patch.dict(os.environ, {"GROQ_API_KEY": "test-key"})
    @patch("data.groq_rag_client.httpx.post")
    def test_explains_payload_too_large_response(self, post):
        post.return_value = httpx.Response(
            413,
            request=httpx.Request("POST", "https://api.groq.com/openai/v1/chat/completions"),
        )

        with self.assertRaisesRegex(ValueError, "HTTP 413.*carga es demasiado grande"):
            self.client.generate("Pregunta", [])

    @patch.dict(os.environ, {"GROQ_API_KEY": "test-key"})
    @patch("data.groq_rag_client.httpx.post")
    def test_rejects_more_images_than_model_limit_before_request(self, post):
        evidence = [
            RAGEvidence(
                reference=f"I{index}",
                kind="image",
                source_id=index,
                identifier=f"IMG-{index}",
                title="Imagen",
                text="Descripción",
                score=0.8,
                image_url=f"https://images.example/{index}.png",
                mime_type="image/png",
            )
            for index in range(1, 5)
        ]

        with self.assertRaisesRegex(ValueError, "máximo de 3 imágenes"):
            self.client.generate("Pregunta", evidence)
        post.assert_not_called()

    @patch.dict(os.environ, {"GROQ_API_KEY": "test-key"})
    @patch("data.groq_rag_client.httpx.post")
    def test_rejects_non_https_image_urls_before_request(self, post):
        evidence = [RAGEvidence(
            reference="I1",
            kind="image",
            source_id=1,
            identifier="IMG-1",
            title="Imagen",
            text="Descripción",
            score=0.8,
            image_url="http://images.example/1.png",
            mime_type="image/png",
        )]

        with self.assertRaisesRegex(ValueError, "HTTPS"):
            self.client.generate("Pregunta", evidence)
        post.assert_not_called()

    @patch.dict(os.environ, {"GROQ_API_KEY": "test-key"})
    @patch("data.groq_rag_client.httpx.post")
    def test_rejects_invalid_json_answer(self, post):
        response = MagicMock()
        response.json.return_value = {
            "choices": [{"message": {"content": "not-json"}}]
        }
        post.return_value = response

        with self.assertRaisesRegex(ValueError, "respuesta JSON"):
            self.client.generate("Pregunta", [])

    def test_prompt_caps_context_without_exceeding_limit(self):
        evidence = [RAGEvidence(
            reference="D1",
            kind="document",
            source_id=1,
            identifier="DOC-1/CHUNK-1",
            title="Manual",
            text="x" * 25_000,
            score=0.9,
        )]

        prompt = self.client._build_prompt("Pregunta", evidence)

        self.assertLessEqual(len(prompt), 20_000)
        self.assertIn("[contenido de evidencia truncado]", prompt)


if __name__ == "__main__":
    unittest.main()
