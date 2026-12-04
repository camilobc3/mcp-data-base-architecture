import asyncio
import base64
import importlib
import inspect
from io import BytesIO
import threading
import unittest
from datetime import date, datetime, timezone
from unittest.mock import MagicMock, patch

from fastmcp import Client
from PIL import Image as PILImage

from business.multimodal_rag_service import RAGExecutionResult
from business.usuario_service import UsuarioService
from data.image_storage_client import DownloadedImage
from models.dto.busqueda_vectorial.imagen_resultado_dto import ImagenResultadoBusquedaDTO
from models.dto.busqueda_vectorial.documento_resultado_dto import (
    DocumentoResultadoBusquedaDTO,
)
from models.dto.busqueda_vectorial.documento_resultado_hibrido_dto import (
    DocumentoResultadoHibridoDTO,
)
from models.dto.rag.respuesta_rag_dto import RespuestaRAGDTO
from models.dto.reporte_cu17.reporte_cu17_dto import ReporteCU17DTO
from test_mcp_controllers import (
    CONTROLLERS,
    HYBRID_TOOLS,
    EVALUATION_TOOLS,
    IMAGE_DISPLAY_TOOLS,
    RAG_TOOLS,
    REPORT_TOOLS,
    VECTOR_TOOLS,
    output_example,
    tool_arguments,
)
from test_services import memory_repository


class MCPProtocolTest(unittest.IsolatedAsyncioTestCase):
    @classmethod
    def setUpClass(cls):
        with patch("data.mongo_repository.MongoClient", return_value=MagicMock()):
            cls.orchestrator = importlib.import_module("presentation.mcp.orchestrator")
            cls.modules = {
                folder: importlib.import_module(f"presentation.mcp.controllers.{folder}_controller")
                for folder in [*CONTROLLERS, "reporte_cu17"]
            }

    async def asyncSetUp(self):
        self.tools = await self.orchestrator.mcp.list_tools()
        self.client = await self.enterAsyncContext(Client(self.orchestrator.mcp))

    def controller_tools(self):
        for tool in self.tools:
            if (
                tool.name.startswith("consultar_dinamicamente_")
                or tool.name
                in VECTOR_TOOLS
                | HYBRID_TOOLS
                | RAG_TOOLS
                | EVALUATION_TOOLS
                | REPORT_TOOLS
            ):
                continue
            folder = tool.fn.__module__.rsplit(".", 1)[1].removesuffix("_controller")
            yield folder, self.modules[folder], tool

    def wire_arguments(self, folder, tool):
        return {
            name: value.model_dump(mode="json") if name == "dto" else value
            for name, value in tool_arguments(folder, tool.fn).items()
        }

    async def test_discovery_preserves_all_82_typed_tools_and_annotations(self):
        tools = await self.client.list_tools()
        self.assertEqual(len(tools), 82)
        self.assertEqual({tool.name for tool in tools}, {tool.name for tool in self.tools})
        for tool in tools:
            with self.subTest(tool=tool.name):
                if tool.name in IMAGE_DISPLAY_TOOLS:
                    self.assertIsNone(tool.outputSchema)
                else:
                    self.assertIsNotNone(tool.outputSchema)
                self.assertIs(
                    tool.annotations.readOnlyHint,
                    tool.name.startswith(("listar_", "obtener_", "consultar_"))
                    or tool.name
                    in VECTOR_TOOLS
                    | HYBRID_TOOLS
                    | RAG_TOOLS
                    | REPORT_TOOLS,
                )
                if tool.annotations.readOnlyHint:
                    self.assertIn(tool.annotations.destructiveHint, (None, False))
                else:
                    self.assertIs(tool.annotations.destructiveHint,
                                  tool.name.startswith(("actualizar_", "eliminar_")))

    async def test_existing_image_search_tools_return_inline_images(self):
        module = importlib.import_module("presentation.mcp.controllers.busqueda_vectorial_controller")
        image = ImagenResultadoBusquedaDTO(
            imagen_id=20003,
            codigo_imagen="IMG-003",
            titulo="Daño estructural en estación",
            descripcion="Corrosión visible en la estructura.",
            url_storage="https://images.example/image.png",
            mime_type="image/png",
            etiquetas=["corrosion"],
            metadata={
                "modalidad": "teleferico",
                "tipo_dano": "corrosion",
                "vehiculo_id": None,
                "mantenimiento_id": None,
                "estacion_id": 28,
            },
            score_similitud=0.91,
        )
        buffer = BytesIO()
        PILImage.new("RGB", (2, 2), color=(20, 40, 60)).save(buffer, format="PNG")
        image_bytes = buffer.getvalue()
        cases = (
            ("buscar_imagenes_por_texto", "buscar_imagenes_por_texto", {"texto": "bus", "limit": 1}),
            ("buscar_imagenes_similares", "buscar_imagenes_similares", {"imagen_id": 22, "limit": 1}),
        )

        for tool_name, service_method, arguments in cases:
            with self.subTest(tool=tool_name):
                service = MagicMock(spec=[service_method])
                getattr(service, service_method).return_value = [image]
                visual_service = MagicMock(spec=["adjuntar_imagenes"])
                visual_service.adjuntar_imagenes.return_value = [
                    (image, DownloadedImage(data=image_bytes, format="png"))
                ]

                with (
                    patch.object(module, "vector_search_service", service),
                    patch.object(module, "imagen_visual_service", visual_service),
                    patch.object(module, "consulta_registro_service"),
                ):
                    result = await self.client.call_tool(
                        tool_name,
                        arguments,
                        raise_on_error=False,
                    )

                self.assertFalse(result.is_error)
                self.assertEqual([item.type for item in result.content], ["text", "image"])
                self.assertIn("IMG-003", result.content[0].text)
                self.assertIn("0.9100", result.content[0].text)
                self.assertNotIn(image.url_storage, result.content[0].text)
                self.assertIsNone(result.structured_content)
                self.assertEqual(result.content[1].mimeType, "image/png")
                self.assertEqual(base64.b64decode(result.content[1].data), image_bytes)
                getattr(service, service_method).assert_called_once()
                visual_service.adjuntar_imagenes.assert_called_once_with([image])

    async def test_text_by_image_returns_descriptions_without_image_blocks(self):
        module = importlib.import_module("presentation.mcp.controllers.busqueda_vectorial_controller")
        image = ImagenResultadoBusquedaDTO(
            imagen_id=20003,
            codigo_imagen="IMG-003",
            titulo="Daño estructural en estación",
            descripcion="Corrosión visible en la estructura.",
            url_storage="https://images.example/image.png",
            mime_type="image/png",
            etiquetas=["corrosion"],
            metadata={
                "modalidad": "teleferico",
                "tipo_dano": "corrosion",
                "vehiculo_id": None,
                "mantenimiento_id": None,
                "estacion_id": 28,
            },
            score_similitud=0.91,
        )
        service = MagicMock(spec=["buscar_texto_por_imagen"])
        service.buscar_texto_por_imagen.return_value = [image]
        visual_service = MagicMock(spec=["adjuntar_imagenes"])

        with (
            patch.object(module, "vector_search_service", service),
            patch.object(module, "imagen_visual_service", visual_service),
            patch.object(module, "consulta_registro_service"),
        ):
            result = await self.client.call_tool(
                "buscar_texto_por_imagen",
                {"imagen_id": 22, "limit": 1},
                raise_on_error=False,
            )

        self.assertFalse(result.is_error)
        self.assertTrue(all(item.type == "text" for item in result.content))
        self.assertTrue(any("Corrosión visible" in item.text for item in result.content))
        self.assertEqual(
            result.structured_content,
            {"result": [image.model_dump(mode="json", by_alias=True)]},
        )
        service.buscar_texto_por_imagen.assert_called_once()
        visual_service.adjuntar_imagenes.assert_not_called()

    async def test_successful_outputs_are_structured_and_typed(self):
        for folder, module, tool in self.controller_tools():
            with self.subTest(tool=tool.name):
                service = MagicMock(spec=[tool.name])
                output = output_example(folder)
                if tool.name.startswith("eliminar_"):
                    value, expected = True, {"deleted": True}
                elif tool.name.startswith(("listar_", "consultar_")):
                    value = [output]
                    expected = {"result": [output.model_dump(mode="json", by_alias=True)]}
                else:
                    value = output
                    expected = output.model_dump(mode="json", by_alias=True)
                getattr(service, tool.name).return_value = value
                with patch.object(module, f"{folder}_service", service):
                    result = await self.client.call_tool(
                        tool.name, self.wire_arguments(folder, tool), raise_on_error=False
                    )
                self.assertFalse(result.is_error)
                self.assertEqual(result.structured_content, expected)
                getattr(service, tool.name).assert_called_once()

    async def test_rag_tool_returns_answer_with_typed_sources(self):
        module = importlib.import_module("presentation.mcp.controllers.rag_controller")
        service = MagicMock(spec=["responder_con_evidencia"])
        response = RespuestaRAGDTO(
            respuesta="El manual indica revisar frenos [D1].",
            evidencia_suficiente=True,
            fuentes=[],
        )
        execution = RAGExecutionResult(
            respuesta=response,
            documentos_recuperados=[],
            imagenes_recuperadas=[],
        )
        service.responder_con_evidencia.return_value = execution
        arguments = {
            "pregunta": "¿Qué recomienda el manual?",
            "limit_documentos": 4,
            "limit_imagenes": 2,
            "estrategia_chunking": "semantic",
        }

        with (
            patch.object(module, "multimodal_rag_service", service),
            patch.object(module, "consulta_registro_service"),
        ):
            result = await self.client.call_tool(
                "responder_pregunta_rag", arguments, raise_on_error=False
            )

        self.assertFalse(result.is_error)
        self.assertEqual(
            result.structured_content,
            response.model_dump(mode="json", by_alias=True),
        )
        service.responder_con_evidencia.assert_called_once_with(
            "¿Qué recomienda el manual?",
            limit_documentos=4,
            limit_imagenes=2,
            estrategia_chunking="semantic",
            modalidad=None,
            tipo_documento=None,
        )

    async def test_rag_comparison_runs_both_strategies_with_identical_filters(self):
        module = importlib.import_module("presentation.mcp.controllers.rag_controller")
        service = MagicMock(spec=["responder_con_evidencia"])
        documents = [
            DocumentoResultadoHibridoDTO(
                documento_id=17,
                doc_id="DOC-17",
                chunk_id="DOC-17-SENT-001",
                titulo_seccion="Frenos",
                tipo_documento="manual_tecnico",
                modalidad="bus",
                estrategia_chunking="sentence_aware",
                tipo_dano_relacionado=None,
                vehiculo_id=8,
                estacion_id=None,
                contenido_chunk="Inspeccionar el sistema de frenos.",
                score_vectorial=0.8,
                posicion_vectorial=1,
                score_textual=3.0,
                posicion_textual=1,
                score_hibrido=0.032,
            )
        ]
        responses = [
            RespuestaRAGDTO(
                respuesta="Respuesta sentence-aware [D1].",
                evidencia_suficiente=True,
                fuentes=[],
            ),
            RespuestaRAGDTO(
                respuesta="Respuesta semantic [D1].",
                evidencia_suficiente=True,
                fuentes=[],
            ),
        ]
        service.responder_con_evidencia.side_effect = [
            RAGExecutionResult(
                respuesta=response,
                documentos_recuperados=documents,
                imagenes_recuperadas=[],
            )
            for response in responses
        ]
        registry = MagicMock()
        arguments = {
            "pregunta": "¿Qué indica el manual sobre los frenos?",
            "limit_documentos": 4,
            "modalidad": "bus",
            "tipo_documento": "manual_tecnico",
        }

        with (
            patch.object(module, "multimodal_rag_service", service),
            patch.object(module, "consulta_registro_service", registry),
        ):
            result = await self.client.call_tool(
                "comparar_estrategias_rag", arguments, raise_on_error=False
            )

        self.assertFalse(result.is_error)
        structured = result.structured_content
        self.assertEqual(
            structured["sentence_aware"]["respuesta"]["respuesta"],
            "Respuesta sentence-aware [D1].",
        )
        self.assertEqual(
            structured["semantic"]["respuesta"]["respuesta"],
            "Respuesta semantic [D1].",
        )
        self.assertEqual(
            [call.kwargs["estrategia_chunking"] for call in
             service.responder_con_evidencia.call_args_list],
            ["sentence_aware", "semantic"],
        )
        for call in service.responder_con_evidencia.call_args_list:
            self.assertEqual(
                call.args,
                ("¿Qué indica el manual sobre los frenos?",),
            )
            self.assertEqual(call.kwargs["limit_documentos"], 4)
            self.assertEqual(call.kwargs["limit_imagenes"], 0)
            self.assertEqual(call.kwargs["modalidad"], "bus")
            self.assertEqual(call.kwargs["tipo_documento"], "manual_tecnico")
        self.assertEqual(registry.registrar_busqueda_documental.call_count, 2)

    async def test_vector_search_tool_persists_evaluation(self):
        module = importlib.import_module(
            "presentation.mcp.controllers.busqueda_vectorial_controller"
        )
        vector_service = MagicMock(spec=["buscar_documentos"])
        consulta_service = MagicMock()
        consulta_service.registrar_busqueda_documental.return_value = 71
        eval_service = MagicMock()
        eval_service.registrar_ejecucion.return_value = 91
        document = DocumentoResultadoBusquedaDTO(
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
        vector_service.buscar_documentos.return_value = [document]
        arguments = {
            "query": "¿Qué indica el manual sobre los frenos?",
            "limit": 4,
            "estrategia_chunking": "semantic",
            "vehiculo_id": 8,
            "modalidad": "bus",
            "tipo_documento": "manual_tecnico",
        }

        with (
            patch.object(module, "vector_search_service", vector_service),
            patch.object(module, "consulta_registro_service", consulta_service),
            patch.object(module, "evaluacion_service", eval_service),
        ):
            result = await self.client.call_tool(
                "buscar_documentos_y_evaluar", arguments, raise_on_error=False
            )

        self.assertFalse(result.is_error)
        structured = result.structured_content
        self.assertEqual(structured["tipo_busqueda"], "VECTORIAL")
        self.assertEqual(structured["consulta_id"], 71)
        self.assertEqual(structured["evaluacion_id"], 91)
        self.assertEqual(structured["resultados"][0]["score_similitud"], 0.91)
        vector_service.buscar_documentos.assert_called_once_with(
            "¿Qué indica el manual sobre los frenos?",
            limit=4,
            estrategia_chunking="semantic",
            vehiculo_id=8,
            estacion_id=None,
            tipo_dano_relacionado=None,
            tipo_documento="manual_tecnico",
            modalidad="bus",
        )
        eval_call = eval_service.registrar_ejecucion.call_args.kwargs
        self.assertEqual(eval_call["consulta_id"], 71)
        self.assertEqual(eval_call["tipo_busqueda"], "VECTORIAL")
        self.assertEqual(eval_call["resultados"], [document])
        self.assertIsNone(eval_call["respuesta_generada"])
        self.assertIsNone(eval_call["evidencia_suficiente"])
        self.assertIsNone(eval_call["modelo_respuesta"])

    async def test_cu17_report_tool_returns_structured_typed_output(self):
        module = importlib.import_module(
            "presentation.mcp.controllers.reporte_cu17_controller"
        )
        service = MagicMock(spec=["generar_reporte"])
        response = ReporteCU17DTO(
            desde=date(2026, 1, 1),
            hasta=date(2026, 1, 31),
            granularidad="mensual",
            actualizado_en=datetime(2026, 2, 1, tzinfo=timezone.utc),
            usos_por_estacion=[],
            recargas_por_estacion=[],
            turnos_por_ruta_vehiculo=[],
        )
        service.generar_reporte.return_value = response
        arguments = {
            "desde": "2026-01-01",
            "hasta": "2026-01-31",
            "granularidad": "mensual",
            "limit": 50,
        }

        with patch.object(module, "reporte_cu17_service", service):
            result = await self.client.call_tool(
                "generar_reporte_cu17", arguments, raise_on_error=False
            )

        self.assertFalse(result.is_error)
        self.assertEqual(
            result.structured_content,
            response.model_dump(mode="json", by_alias=True),
        )
        service.generar_reporte.assert_called_once_with(
            desde=date(2026, 1, 1),
            hasta=date(2026, 1, 31),
            granularidad="mensual",
            limit=50,
        )

    async def test_empty_lists_have_an_explicit_structured_result(self):
        for folder, module, tool in self.controller_tools():
            if not tool.name.startswith(("listar_", "consultar_")):
                continue
            with self.subTest(tool=tool.name):
                service = MagicMock(spec=[tool.name])
                getattr(service, tool.name).return_value = []
                arguments = {"query": "{}"} if tool.name == "consultar_usuarios" else {}
                with patch.object(module, f"{folder}_service", service):
                    result = await self.client.call_tool(tool.name, arguments)
                self.assertFalse(result.is_error)
                self.assertEqual(result.structured_content, {"result": []})
                getattr(service, tool.name).assert_called_once_with(
                    *(("{}",) if arguments else ()), limit=100, offset=0
                )

    async def test_service_failures_are_protocol_errors_without_sensitive_details(self):
        sensitive = "mongodb://admin:secret@private-host/database"
        for folder, module, tool in self.controller_tools():
            for error in (ValueError("controlled failure"), RuntimeError(sensitive), RuntimeError()):
                with self.subTest(tool=tool.name, error=repr(error)):
                    service = MagicMock(spec=[tool.name])
                    getattr(service, tool.name).side_effect = error
                    with patch.object(module, f"{folder}_service", service), patch(
                        "presentation.mcp.errors.logger"
                    ):
                        result = await self.client.call_tool(
                            tool.name, self.wire_arguments(folder, tool), raise_on_error=False
                        )
                    self.assertTrue(result.is_error)
                    text = " ".join(getattr(content, "text", "") for content in result.content)
                    self.assertTrue(text.strip())
                    if isinstance(error, ValueError):
                        self.assertIn("controlled failure", text)
                    else:
                        self.assertNotIn(sensitive, text)
                        self.assertNotIn("secret", text)
                    getattr(service, tool.name).assert_called_once()

    async def test_missing_required_dto_fields_are_rejected_before_the_service(self):
        for folder, module, tool in self.controller_tools():
            if not tool.name.startswith(("crear_", "actualizar_")):
                continue
            dto = inspect.signature(tool.fn).parameters["dto"].annotation
            for field, definition in dto.model_fields.items():
                if not definition.is_required():
                    continue
                with self.subTest(tool=tool.name, missing=field):
                    arguments = self.wire_arguments(folder, tool)
                    arguments["dto"].pop(field)
                    service = MagicMock(spec=[tool.name])
                    with patch.object(module, f"{folder}_service", service):
                        result = await self.client.call_tool(
                            tool.name, arguments, raise_on_error=False
                        )
                    self.assertTrue(result.is_error)
                    getattr(service, tool.name).assert_not_called()

    async def test_missing_resources_are_protocol_errors(self):
        for folder, module, tool in self.controller_tools():
            if not tool.name.startswith(("obtener_", "actualizar_", "eliminar_")):
                continue
            with self.subTest(tool=tool.name):
                service = MagicMock(spec=[tool.name])
                getattr(service, tool.name).return_value = (
                    False if tool.name.startswith("eliminar_") else None
                )
                with patch.object(module, f"{folder}_service", service):
                    result = await self.client.call_tool(
                        tool.name, self.wire_arguments(folder, tool), raise_on_error=False
                    )
                self.assertTrue(result.is_error)
                self.assertTrue(any(getattr(content, "text", "").strip()
                                    for content in result.content))
                getattr(service, tool.name).assert_called_once()

    async def test_all_get_ids_reject_booleans_and_values_outside_signed_bson_int64(self):
        for folder, module, tool in self.controller_tools():
            if not tool.name.startswith("obtener_"):
                continue
            parameter = next(iter(inspect.signature(tool.fn).parameters))
            for invalid in (True, False, -(2**63) - 1, 2**63):
                with self.subTest(tool=tool.name, invalid=invalid):
                    service = MagicMock(spec=[tool.name])
                    with patch.object(module, f"{folder}_service", service):
                        result = await self.client.call_tool(
                            tool.name, {parameter: invalid}, raise_on_error=False
                        )
                    self.assertTrue(result.is_error)
                    getattr(service, tool.name).assert_not_called()

    async def test_all_get_ids_accept_both_signed_bson_int64_boundaries(self):
        for folder, module, tool in self.controller_tools():
            if not tool.name.startswith("obtener_"):
                continue
            parameter = next(iter(inspect.signature(tool.fn).parameters))
            for boundary in (-(2**63), 2**63 - 1):
                with self.subTest(tool=tool.name, boundary=boundary):
                    service = MagicMock(spec=[tool.name])
                    getattr(service, tool.name).return_value = output_example(folder)
                    with patch.object(module, f"{folder}_service", service):
                        result = await self.client.call_tool(
                            tool.name, {parameter: boundary}, raise_on_error=False
                        )
                    self.assertFalse(result.is_error)
                    getattr(service, tool.name).assert_called_once_with(boundary)

    async def test_sync_service_runs_in_a_worker_without_blocking_the_event_loop(self):
        entered = threading.Event()
        release = threading.Event()
        finished = threading.Event()
        ticked = asyncio.Event()

        def blocking_service(limit, offset):
            entered.set()
            try:
                # A watchdog also lets a broken, event-loop-blocking implementation exit.
                release.wait(timeout=3)
                return []
            finally:
                finished.set()

        async def ticker():
            while not entered.is_set():
                await asyncio.sleep(0.005)
            for _ in range(5):
                await asyncio.sleep(0.01)
            if not finished.is_set():
                ticked.set()

        service = MagicMock(spec=["listar_usuarios"])
        service.listar_usuarios.side_effect = blocking_service
        with patch.object(self.modules["usuario"], "usuario_service", service):
            ticking = asyncio.create_task(ticker())
            calling = asyncio.create_task(self.client.call_tool("listar_usuarios", {}))
            try:
                await asyncio.wait_for(ticked.wait(), timeout=2)
                self.assertTrue(entered.is_set())
                self.assertFalse(finished.is_set())
                self.assertFalse(calling.done())
            finally:
                release.set()
                ticking.cancel()
                await asyncio.gather(ticking, return_exceptions=True)
                result = await asyncio.wait_for(calling, timeout=5)
        self.assertFalse(result.is_error)
        self.assertEqual(result.structured_content, {"result": []})
        service.listar_usuarios.assert_called_once_with(limit=100, offset=0)

    async def test_usuario_crud_reaches_real_service_and_mapper_with_memory_persistence(self):
        repository = memory_repository("usuario")
        counter = MagicMock(spec=["obtenerSiguienteId"])
        counter.obtenerSiguienteId.return_value = 900001
        service = UsuarioService(repository=repository, contador_service=counter)
        create_tool = next(tool for tool in self.tools if tool.name == "crear_usuario")
        arguments = self.wire_arguments("usuario", create_tool)
        with patch.object(self.modules["usuario"], "usuario_service", service):
            created = await self.client.call_tool("crear_usuario", arguments)
            self.assertEqual(created.structured_content["_id"], 900001)
            counter.obtenerSiguienteId.assert_called_once_with(repository.collection.name)
            counter.reset_mock()
            found = await self.client.call_tool("obtener_usuario", {"usuario_id": 900001})
            self.assertEqual(found.structured_content, created.structured_content)
            listed = await self.client.call_tool("listar_usuarios", {"limit": 1, "offset": 0})
            self.assertEqual(listed.structured_content, {"result": [created.structured_content]})
            arguments["dto"]["nombre"] = "Prueba MCP"
            updated = await self.client.call_tool(
                "actualizar_usuario", {"usuario_id": 900001, **arguments}
            )
            self.assertEqual(updated.structured_content["_id"], 900001)
            self.assertEqual(updated.structured_content["nombre"], "Prueba MCP")
            queried = await self.client.call_tool(
                "consultar_usuarios", {"query": '{"nombre": "Prueba MCP"}'}
            )
            self.assertEqual(queried.structured_content, {"result": [updated.structured_content]})
            deleted = await self.client.call_tool("eliminar_usuario", {"usuario_id": 900001})
            self.assertEqual(deleted.structured_content, {"deleted": True})
            absent = await self.client.call_tool(
                "obtener_usuario", {"usuario_id": 900001}, raise_on_error=False
            )
            self.assertTrue(absent.is_error)
            self.assertEqual(repository.findAll(), [])
            counter.obtenerSiguienteId.assert_not_called()


if __name__ == "__main__":
    unittest.main()
