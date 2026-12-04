import importlib
import json
import os
import unittest
from datetime import datetime, timezone
from unittest.mock import MagicMock, patch

import httpx
from bson import ObjectId
from fastmcp import Client
from pydantic import ValidationError

from business.consulta_dinamica_service import ConsultaDinamicaService
from business.generador_consulta import GeneradorConsulta
from data.gemini_client import GeminiClient
from data.mongo_repository import DYNAMIC_COLLECTIONS, MongoRepository
from data.repository import Repository
from models.dto.consulta_dinamica_entrada_dto import ConsultaDinamicaEntradaDTO
from models.dto.consulta_dinamica_salida_dto import ConsultaDinamicaSalidaDTO
from test_mcp_controllers import CONTROLLERS


class ConsultaDinamicaTest(unittest.TestCase):
    def test_dto_rejects_missing_extra_and_empty_request(self):
        for value in ({}, {"consulta": ""}, {"consulta": "  "},
                      {"consulta": "Usuarios", "limit": 100}, {"consulta": 123}):
            with self.subTest(value=value), self.assertRaises(ValidationError):
                ConsultaDinamicaEntradaDTO.model_validate(value)

    def test_service_uses_interfaces_and_returns_actual_count(self):
        generator = MagicMock(spec=GeneradorConsulta)
        repository = MagicMock(spec=Repository)
        generator.generar.return_value = '{"coleccion":"usuarios","operacion":"find"}'
        repository.query.return_value = [{"nombre": "Ana", "dato": {"lista": [1, True, None]}}]
        service = ConsultaDinamicaService(generator, repository)
        dto = ConsultaDinamicaEntradaDTO(consulta="Busca usuarios")
        output = service.consultar(dto)
        generator.generar.assert_called_once_with(dto.consulta, service.DATABASE_TOON)
        repository.query.assert_called_once_with(generator.generar.return_value, limit=100, dinamica=True)
        self.assertEqual(output.total, 1)
        self.assertEqual(output.model_dump(mode="json")["resultados"], repository.query.return_value)
        repository.query.return_value = []
        self.assertEqual(service.consultar(dto).model_dump(), {"resultados": [], "total": 0})

    def test_static_toon_covers_real_entity_and_embedded_fields(self):
        # Verificacion estatica en pruebas, no un proveedor/serializador en runtime.
        import dataclasses
        import typing

        aliases = {
            "UbicacionResumen": "Ubicacion", "TorniqueteEntity": "Torniquete",
            "BusResumen": "Bus", "MetroResumen": "Metro", "CableResumen": "Cable",
            "HorariosResumen": "Horario", "TrayectosResumen": "Trayecto",
            "TarifaEntity": "Tarifa", "RepuestoResumen": "Repuesto",
            "ConsultaCasoPrueba": "CasoPrueba", "ConsultaEjecucion": "Ejecucion",
            "ConsultaResultadoTexto": "ResultadoTexto", "ConsultaResultadoImagen": "ResultadoImagen",
            "ConsultaChunkRef": "ChunkRef", "ConsultaImagenRef": "ImagenRef",
            "EvaluacionMetricas": "Metricas",
        }
        types = {}
        current = None
        context = ConsultaDinamicaService.DATABASE_TOON
        for line in context.split("tipos:\n", 1)[1].split("\nnotas:", 1)[0].splitlines():
            if line.startswith("  ") and not line.startswith("    "):
                current = line.strip().removesuffix(":")
                types[current] = set()
            elif line.startswith("    "):
                types[current].add(line.strip().split(":", 1)[0])
        pending = []
        for domain in (
            *CONTROLLERS, "consulta", "documento_original", "documento_chunk",
            "imagen", "evaluacion",
        ):
            module = importlib.import_module(f"models.entity.{domain}_entity")
            cls = next(cls for cls in vars(module).values()
                       if isinstance(cls, type) and cls.__module__ == module.__name__)
            pending.append(cls)
        seen = set()
        while pending:
            cls = pending.pop()
            if cls in seen:
                continue
            seen.add(cls)
            name = aliases.get(cls.__name__, cls.__name__.removesuffix("Entity"))
            with self.subTest(entity=cls.__name__):
                self.assertEqual(types[name], {field.name for field in dataclasses.fields(cls)})
            for annotation in typing.get_type_hints(cls).values():
                stack = [annotation]
                while stack:
                    item = stack.pop()
                    if dataclasses.is_dataclass(item):
                        pending.append(item)
                    stack.extend(typing.get_args(item))
        self.assertEqual(len(types), len(seen))
        names = {line.strip().split(",")[0] for line in context.split("tipos:", 1)[0].splitlines()[1:]}
        self.assertEqual(names, set(DYNAMIC_COLLECTIONS))


class GeminiClientTest(unittest.TestCase):
    @patch.dict(os.environ, {"GEMINI_API_KEY": "test-only", "GEMINI_MODEL": "gemini-2.5-flash"})
    @patch("data.gemini_client.httpx.post")
    def test_request_contains_context_and_returns_only_json(self, post):
        text = '{"coleccion":"usuarios","operacion":"find","filtro":{}}'
        post.return_value.json.return_value = {
            "candidates": [{"finishReason": "STOP", "content": {"parts": [{"text": text}]}}]
        }
        self.assertEqual(GeminiClient().generar("Solicitud", "Contexto TOON"), text)
        kwargs = post.call_args.kwargs
        self.assertEqual(kwargs["headers"], {"x-goog-api-key": "test-only"})
        self.assertNotIn("test-only", post.call_args.args[0])
        self.assertIn("Contexto TOON", kwargs["json"]["systemInstruction"]["parts"][0]["text"])
        self.assertEqual(kwargs["json"]["contents"][0]["parts"][0]["text"], "Solicitud")
        self.assertEqual(kwargs["json"]["generationConfig"]["responseMimeType"], "application/json")

    @patch.dict(os.environ, {"GEMINI_API_KEY": "test-only"})
    @patch("data.gemini_client.httpx.post")
    def test_failures_and_invalid_responses_are_controlled(self, post):
        responses = [
            {}, {"candidates": []},
            {"candidates": [{"finishReason": "MAX_TOKENS"}]},
            {"candidates": [{"finishReason": "STOP", "content": {"parts": [{"text": "```json\n{}\n```"}]}}]},
            {"candidates": [{"finishReason": "STOP", "content": {"parts": [{"text": "[]"}]}}]},
        ]
        for payload in responses:
            with self.subTest(payload=payload):
                post.return_value.json.return_value = payload
                with self.assertRaisesRegex(ValueError, "Gemini no pudo"):
                    GeminiClient().generar("Pregunta", "Contexto")
        post.side_effect = httpx.ReadTimeout("sensitive provider response")
        with self.assertRaisesRegex(ValueError, "Gemini no pudo") as caught:
            GeminiClient().generar("Pregunta", "Contexto")
        self.assertNotIn("sensitive", str(caught.exception))

    @patch.dict(os.environ, {}, clear=True)
    @patch("data.gemini_client.httpx.post")
    def test_missing_key_does_not_call_provider(self, post):
        with self.assertRaisesRegex(ValueError, "GEMINI_API_KEY"):
            GeminiClient().generar("Pregunta", "Contexto")
        post.assert_not_called()


class DynamicRepositoryTest(unittest.TestCase):
    def setUp(self):
        self.client = MagicMock()
        self.repository = MongoRepository("usuarios", client=self.client)
        self.database = self.repository.collection.database
        self.collection = self.database.__getitem__.return_value.with_options.return_value
        self.cursor = MagicMock()
        for method in ("sort", "skip", "limit", "max_time_ms"):
            getattr(self.cursor, method).return_value = self.cursor
        self.cursor.__iter__.side_effect = lambda: iter([{"_id": 1}])
        self.collection.find.return_value = self.cursor
        self.collection.aggregate.return_value = self.cursor

    def query(self, **parameters):
        return self.repository.query(json.dumps(parameters), dinamica=True)

    @patch.dict(os.environ, {"MONGO_RECARGAS_COLLECTION": "RecargasCustom", "MONGO_QUERY_TIMEOUT_MS": "1234"})
    def test_global_find_uses_configured_collection_and_caps_results(self):
        original = self.repository.collection
        self.query(coleccion="recargas", operacion="find", filtro={"monto": {"$gte": 10}}, limite=500)
        self.database.__getitem__.assert_called_with("RecargasCustom")
        self.collection.find.assert_called_once_with({"monto": {"$gte": 10}}, None)
        self.cursor.limit.assert_called_once_with(100)
        self.cursor.max_time_ms.assert_called_once_with(1234)
        self.assertIs(self.repository.collection, original)
        self.cursor.__exit__.assert_called_once()

    @patch.dict(os.environ, {
        "MONGO_DOCUMENTOS_ORIGINALES_COLLECTION": "DocumentosOriginalesCustom",
        "MONGO_CHUNKS_DOCUMENTOS_COLLECTION": "ChunksDocumentosCustom",
    })
    def test_document_collections_resolve_independently(self):
        for logical_name, physical_name in (
            ("documentos_originales", "DocumentosOriginalesCustom"),
            ("chunks_documentos", "ChunksDocumentosCustom"),
        ):
            with self.subTest(collection=logical_name):
                self.query(coleccion=logical_name, operacion="find", filtro={})
                self.database.__getitem__.assert_called_with(physical_name)
                self.database.__getitem__.reset_mock()

    def test_aggregate_preserves_standard_stages_and_appends_final_limit(self):
        pipeline = [
            {"$match": {"estado": "ACTIVA"}},
            {"$lookup": {
                "from": "usuarios",
                "localField": "tarjeta.usuario_id",
                "foreignField": "_id",
                "as": "usuario",
            }},
            {"$group": {"_id": "$forma_pago", "monto_total": {"$sum": "$monto"}}},
            {"$project": {"_id": 1, "monto_total": 1}},
        ]
        self.query(coleccion="recargas", operacion="aggregate", pipeline=pipeline, limite=500)
        self.collection.aggregate.assert_called_once_with(
            [*pipeline, {"$limit": 100}], maxTimeMS=5000, allowDiskUse=False
        )

    @patch.dict(os.environ, {"MONGO_USUARIOS_COLLECTION": "Personas"})
    def test_lookup_and_facet_validate_recursively_and_resolve_collection(self):
        self.query(coleccion="tarjetas", operacion="aggregate", pipeline=[
            {"$lookup": {"from": "usuarios", "localField": "usuario.usuario_id", "foreignField": "_id", "as": "actual"}},
            {"$facet": {"datos": [{"$project": {"actual": 1}}]}},
        ])
        pipeline = self.collection.aggregate.call_args.args[0]
        self.assertEqual(pipeline[0]["$lookup"]["from"], "Personas")
        self.assertEqual(pipeline[-1], {"$limit": 100})

    def test_invalid_queries_never_access_target_collection(self):
        invalid = [
            {"coleccion": "admin", "operacion": "find"},
            {"coleccion": "usuarios", "operacion": "delete"},
            {"coleccion": "usuarios", "operacion": "find", "limite": True},
            {"coleccion": "usuarios", "operacion": "find", "limite": 0},
            {"coleccion": "usuarios", "operacion": "find", "filtro": []},
            {"coleccion": "usuarios", "operacion": "find", "filtro": {"$where": "code"}},
            {"coleccion": "usuarios", "operacion": "find", "filtro": {"_id": float("nan")}},
            {"coleccion": "usuarios", "operacion": "find", "orden": {"nombre": True}},
            {"coleccion": "usuarios", "operacion": "find", "proyeccion": {"x": {"$function": {}}}},
            {"coleccion": "usuarios", "operacion": "find", "upsert": True},
        ]
        pipelines = [
            [{"$out": "copias"}], [{"$merge": "usuarios"}], [{"$unknown": {}}],
            [{"$facet": {"oculto": [{"$out": "copias"}]}}],
            [{"$lookup": {"from": "usuarios", "pipeline": [{"$merge": "copias"}], "as": "datos"}}],
            [{"$group": {"_id": None, "x": {"$accumulator": {"init": "code"}}}}],
            [{"$project": {"x": {"$function": {"body": "code"}}}}],
        ]
        invalid.extend({"coleccion": "usuarios", "operacion": "aggregate", "pipeline": pipeline}
                       for pipeline in pipelines)
        for parameters in invalid:
            with self.subTest(parameters=parameters), self.assertRaises(ValueError):
                self.query(**parameters)
        self.database.__getitem__.assert_not_called()
        self.collection.find.assert_not_called()
        self.collection.aggregate.assert_not_called()

    def test_extended_json_dates_work_in_filters_and_results(self):
        date = datetime(2026, 1, 1, tzinfo=timezone.utc)
        object_id = ObjectId()
        self.cursor.__iter__.side_effect = lambda: iter([{"_id": object_id, "fecha": date}])
        result = self.query(coleccion="usuarios", operacion="find", filtro={
            "fecha_registro": {"$gte": {"$date": "2026-01-01T00:00:00Z"}}
        })
        actual = self.collection.find.call_args.args[0]["fecha_registro"]["$gte"]
        self.assertEqual(actual.replace(tzinfo=timezone.utc), date)
        self.assertEqual(result[0]["_id"], {"$oid": str(object_id)})
        self.assertEqual(result[0]["fecha"], {"$date": "2026-01-01T00:00:00Z"})
        json.dumps(ConsultaDinamicaSalidaDTO(resultados=result, total=1).model_dump(mode="json"))


class DynamicMCPTest(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        with patch("data.mongo_repository.MongoClient", return_value=MagicMock()):
            self.orchestrator = importlib.import_module("presentation.mcp.orchestrator")
        self.client = await self.enterAsyncContext(Client(self.orchestrator.mcp))

    async def test_all_controllers_share_service_and_typed_global_contract(self):
        output = ConsultaDinamicaSalidaDTO(resultados=[{"arbitrario": [1, "a"]}], total=1)
        for folder in CONTROLLERS:
            module = importlib.import_module(f"presentation.mcp.controllers.{folder}_controller")
            self.assertIs(module.consulta_dinamica_service, self.orchestrator.consulta_dinamica_service)
            with patch.object(self.orchestrator.consulta_dinamica_service, "consultar", return_value=output) as call:
                response = await self.client.call_tool(
                    f"consultar_dinamicamente_{folder}", {"dto": {"consulta": "Consulta global"}}
                )
                self.assertFalse(response.is_error)
                self.assertEqual(response.structured_content, output.model_dump(mode="json"))
                self.assertIsInstance(call.call_args.args[0], ConsultaDinamicaEntradaDTO)
        tools = {tool.name: tool for tool in await self.client.list_tools()}
        for folder in CONTROLLERS:
            tool = tools[f"consultar_dinamicamente_{folder}"]
            self.assertTrue(tool.annotations.readOnlyHint)
            self.assertEqual(set(tool.outputSchema["properties"]), {"resultados", "total"})

    async def test_mcp_reaches_generator_service_and_repository_and_returns_json(self):
        service = self.orchestrator.consulta_dinamica_service
        with patch.object(service.generador, "generar", return_value='{"coleccion":"recargas","operacion":"find"}') as generate, patch.object(
            service.repository, "query", return_value=[{"monto": 123.0}]
        ) as query, patch.object(self.orchestrator.consulta_registro_service, "registrar"):
            response = await self.client.call_tool("consultar_dinamicamente_usuario", {
                "dto": {"consulta": "Lista recargas"}
            })
        self.assertFalse(response.is_error)
        self.assertEqual(response.structured_content, {"resultados": [{"monto": 123.0}], "total": 1})
        generate.assert_called_once_with("Lista recargas", service.DATABASE_TOON)
        query.assert_called_once_with(generate.return_value, limit=100, dinamica=True)

    async def test_invalid_input_and_provider_failure_are_mcp_errors(self):
        service = self.orchestrator.consulta_dinamica_service
        with patch.object(service, "consultar") as call:
            for dto in ({}, {"consulta": ""}, {"consulta": "Usuarios", "extra": 1}):
                response = await self.client.call_tool(
                    "consultar_dinamicamente_usuario", {"dto": dto}, raise_on_error=False
                )
                self.assertTrue(response.is_error)
            call.assert_not_called()
        with patch.object(service.generador, "generar", side_effect=ValueError("Gemini no disponible")), patch.object(
            service.repository, "query"
        ) as query:
            response = await self.client.call_tool(
                "consultar_dinamicamente_usuario", {"dto": {"consulta": "Usuarios"}}, raise_on_error=False
            )
            self.assertTrue(response.is_error)
            query.assert_not_called()


if __name__ == "__main__":
    unittest.main()
