"""Flujo MCP en proceso: capas reales, HTTP externo y driver Mongo simulados."""

import importlib
import json
import os
import unittest
from unittest.mock import MagicMock, patch

import httpx
from fastmcp import Client

from data.gemini_client import GeminiClient
from data.mongo_repository import MongoRepository
from models.dto.consulta_dinamica_entrada_dto import ConsultaDinamicaEntradaDTO
from models.dto.consulta_dinamica_salida_dto import ConsultaDinamicaSalidaDTO


class ConsultaDinamicaFlujoTest(unittest.IsolatedAsyncioTestCase):
    solicitud = "Agrupa las recargas por forma de pago y suma sus montos"
    grupo = {"$group": {"_id": "$forma_pago", "monto_total": {"$sum": "$monto"}}}

    async def asyncSetUp(self):
        # No cargar .env ni permitir conexiones a datos reales, incluso al importar.
        self.enterContext(patch.dict(os.environ, {
            "GEMINI_API_KEY": "synthetic-flow-test-key",
            "GEMINI_MODEL": "gemini-2.5-flash",
            "MONGO_DATABASE": "synthetic_flow_test",
            "MONGO_RECARGAS_COLLECTION": "recargas_sinteticas",
            "MONGO_QUERY_TIMEOUT_MS": "1234",
        }, clear=True))
        self.mongo_client = MagicMock()
        self.enterContext(patch("data.mongo_repository.MongoClient", return_value=self.mongo_client))
        orchestrator = importlib.import_module("presentation.mcp.orchestrator")
        self.service = orchestrator.consulta_dinamica_service
        self.enterContext(patch.object(
            orchestrator.consulta_registro_service,
            "registrar",
        ))
        self.repository = MongoRepository("usuarios", client=self.mongo_client)
        self.enterContext(patch.object(self.service, "repository", self.repository))
        self.enterContext(patch.object(self.service, "generador", GeminiClient()))

        self.database = self.repository.collection.database
        self.collection = self.database.__getitem__.return_value.with_options.return_value
        self.rows = [
            {"_id": "EFECTIVO", "monto_total": 50000.0},
            {"_id": "TRANSFERENCIA", "monto_total": 25000.0},
        ]
        self.cursor = MagicMock()
        self.cursor.__iter__.side_effect = lambda: iter(self.rows)
        self.collection.aggregate.return_value = self.cursor

        self.plan = {"coleccion": "recargas", "operacion": "aggregate",
                     "pipeline": [self.grupo], "limite": 500}
        self.post = self.enterContext(patch("data.gemini_client.httpx.post"))
        self.post.return_value = httpx.Response(200, request=httpx.Request(
            "POST", "https://generativelanguage.googleapis.com/test"), json={
                "candidates": [{"finishReason": "STOP", "content": {
                    "parts": [{"text": json.dumps(self.plan)}],
                }}],
            })
        self.client = await self.enterAsyncContext(Client(orchestrator.mcp))

    async def consultar(self, dto=None):
        return await self.client.call_tool(
            "consultar_dinamicamente_recarga",
            {"dto": {"consulta": self.solicitud} if dto is None else dto},
            raise_on_error=False,
        )

    async def test_consulta_recargas_recorre_todas_las_capas_en_orden(self):
        # Los spies delegan en las implementaciones reales: no sustituyen su salida.
        with patch.object(self.service, "consultar", wraps=self.service.consultar) as servicio, \
                patch.object(self.service.generador, "generar", wraps=self.service.generador.generar) as generar, \
                patch.object(self.repository, "query", wraps=self.repository.query) as query:
            orden = MagicMock()
            for name, mock in (("servicio", servicio), ("generar", generar),
                               ("http", self.post), ("query", query),
                               ("aggregate", self.collection.aggregate)):
                orden.attach_mock(mock, name)
            response = await self.consultar()

        self.assertFalse(response.is_error)
        servicio.assert_called_once()
        dto = servicio.call_args.args[0]
        self.assertIsInstance(dto, ConsultaDinamicaEntradaDTO)
        self.assertEqual(dto.consulta, self.solicitud)
        generar.assert_called_once_with(self.solicitud, self.service.DATABASE_TOON)
        query.assert_called_once_with(json.dumps(self.plan), limit=100, dinamica=True)

        self.post.assert_called_once()
        url = self.post.call_args.args[0]
        request = self.post.call_args.kwargs
        self.assertEqual(url, "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent")
        self.assertEqual(request["headers"], {"x-goog-api-key": "synthetic-flow-test-key"})
        self.assertEqual(request["json"]["contents"], [
            {"role": "user", "parts": [{"text": self.solicitud}]},
        ])
        self.assertIn(self.service.DATABASE_TOON,
                      request["json"]["systemInstruction"]["parts"][0]["text"])
        self.assertEqual(request["timeout"], 30.0)

        self.database.__getitem__.assert_called_once_with("recargas_sinteticas")
        self.collection.aggregate.assert_called_once_with(
            [self.grupo, {"$limit": 100}], maxTimeMS=1234, allowDiskUse=False,
        )
        self.collection.find.assert_not_called()
        self.cursor.__exit__.assert_called_once()
        calls = [item[0] for item in orden.mock_calls]
        self.assertEqual([name for name in calls if name in {
            "servicio", "generar", "http", "query", "aggregate",
        }], ["servicio", "generar", "http", "query", "aggregate"])

        output = ConsultaDinamicaSalidaDTO.model_validate(response.structured_content)
        self.assertEqual(output.resultados, self.rows)
        self.assertEqual(output.total, 2)
        self.assertEqual(response.structured_content,
                         {"resultados": self.rows, "total": 2})

    async def test_sin_resultados_devuelve_lista_vacia_y_total_cero(self):
        self.rows = []
        response = await self.consultar()
        self.assertFalse(response.is_error)
        self.assertEqual(response.structured_content, {"resultados": [], "total": 0})
        self.post.assert_called_once()
        self.collection.aggregate.assert_called_once()

    async def test_entrada_invalida_detiene_el_flujo_antes_de_gemini(self):
        response = await self.consultar({"consulta": "   "})
        self.assertTrue(response.is_error)
        self.post.assert_not_called()
        self.database.__getitem__.assert_not_called()
        self.collection.aggregate.assert_not_called()

    async def test_timeout_gemini_devuelve_error_mcp_sin_consultar_mongo(self):
        self.post.side_effect = httpx.ReadTimeout("detalle privado del proveedor")
        response = await self.consultar()
        self.assertTrue(response.is_error)
        text = " ".join(part.text for part in response.content if hasattr(part, "text"))
        self.assertIn("Gemini no pudo", text)
        self.assertNotIn("detalle privado", text)
        self.database.__getitem__.assert_not_called()
        self.collection.aggregate.assert_not_called()

    async def test_plan_de_escritura_generado_es_rechazado_antes_del_driver(self):
        self.post.return_value = httpx.Response(200, request=httpx.Request(
            "POST", "https://generativelanguage.googleapis.com/test"), json={
                "candidates": [{"finishReason": "STOP", "content": {
                    "parts": [{"text": json.dumps({
                        "coleccion": "recargas", "operacion": "aggregate",
                        "pipeline": [{"$out": "copias"}],
                    })}],
                }}],
            })
        response = await self.consultar()
        self.assertTrue(response.is_error)
        self.post.assert_called_once()
        self.database.__getitem__.assert_not_called()
        self.collection.aggregate.assert_not_called()


if __name__ == "__main__":
    unittest.main()
