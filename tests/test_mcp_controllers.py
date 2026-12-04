import ast
import asyncio
import importlib
import inspect
import unittest
from copy import deepcopy
from pathlib import Path
from unittest.mock import MagicMock, patch

from fastmcp.exceptions import ToolError

from test_dto_contracts import get_dto, load_example


CONTROLLERS = {
    "usuario": ("usuarios", "Usuarios"),
    "vendedor": ("vendedores", "Vendedores"),
    "conductor": ("conductores", "Conductores"),
    "mecanico": ("mecanicos", "Mecanicos"),
    "vehiculo": ("vehiculos", "Vehiculos"),
    "estacion": ("estaciones", "Estaciones"),
    "ruta": ("rutas", "Rutas"),
    "tarjeta": ("tarjetas", "Tarjetas"),
    "recarga": ("recargas", "Recargas"),
    "uso_tarjeta": ("usos_tarjeta", "Uso_Tarjeta"),
    "turno": ("turnos", "Turnos"),
    "mantenimiento": ("mantenimientos", "Mantenimientos"),
}
REFERENCES = {
    "tarjeta": ("usuario",),
    "recarga": ("tarjeta", "vendedor", "estacion"),
    "uso_tarjeta": ("tarjeta", "torniquete"),
    "turno": ("conductor", "vehiculo", "ruta"),
    "mantenimiento": ("vehiculo", "mecanico"),
}
VECTOR_TOOLS = {
    "buscar_documentos",
    "buscar_imagenes_por_texto",
    "buscar_imagenes_similares",
    "buscar_texto_por_imagen",
}
IMAGE_DISPLAY_TOOLS = {
    "buscar_imagenes_por_texto",
    "buscar_imagenes_similares",
}
HYBRID_TOOLS = {"buscar_documentos_hibrida"}
RAG_TOOLS = {"responder_pregunta_rag", "comparar_estrategias_rag"}
EVALUATION_TOOLS = {"buscar_documentos_y_evaluar"}
REPORT_TOOLS = {"generar_reporte_cu17"}


def tool_arguments(folder, function):
    result = {}
    for name, parameter in inspect.signature(function).parameters.items():
        if name == "dto":
            document = deepcopy(load_example(CONTROLLERS[folder][1]))
            if isinstance(document, list):
                document = document[0]
            document.pop("_id")
            for reference in REFERENCES.get(folder, ()):
                snapshot = document.pop(reference)
                document[f"{reference}_id"] = snapshot[f"{reference}_id"]
                if reference == "torniquete":
                    document["estacion_id"] = snapshot["estacion_id"]
            if folder == "ruta":
                for trayecto in document["trayectos"]:
                    trayecto.pop("nombre_estacion")
            result[name] = parameter.annotation.model_validate(document)
        elif parameter.default is not inspect.Parameter.empty:
            result[name] = parameter.default
        else:
            result[name] = "{}" if name == "query" else 7
    return result


def output_example(folder):
    example = load_example(CONTROLLERS[folder][1])
    if isinstance(example, list):
        example = example[0]
    return get_dto(folder, "salida").model_validate(example)


class MCPControllersTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with patch("data.mongo_repository.MongoClient", return_value=MagicMock()):
            cls.orchestrator = importlib.import_module("presentation.mcp.orchestrator")
            cls.modules = {
                folder: importlib.import_module(f"presentation.mcp.controllers.{folder}_controller")
                for folder in [*CONTROLLERS, "reporte_cu17"]
            }
        cls.tools = asyncio.run(cls.orchestrator.mcp.list_tools())

    def controller_tools(self):
        for tool in self.tools:
            if (
                tool.name.startswith("consultar_dinamicamente_")
                or tool.name in (
                    VECTOR_TOOLS
                    | HYBRID_TOOLS
                    | RAG_TOOLS
                    | EVALUATION_TOOLS
                    | REPORT_TOOLS
                )
            ):
                continue
            folder = tool.fn.__module__.rsplit(".", 1)[1].removesuffix("_controller")
            yield folder, self.modules[folder], tool

    def test_all_82_tools_are_registered_once_from_the_new_modules(self):
        expected = {"consultar_usuarios"}
        for folder, (plural, _) in CONTROLLERS.items():
            expected.update({f"crear_{folder}", f"listar_{plural}", f"obtener_{folder}",
                             f"actualizar_{folder}", f"eliminar_{folder}",
                             f"consultar_dinamicamente_{folder}"})
        expected.add("generar_reporte_cu17")
        expected_tools = (
            expected
            | VECTOR_TOOLS
            | HYBRID_TOOLS
            | RAG_TOOLS
            | EVALUATION_TOOLS
            | REPORT_TOOLS
        )
        self.assertEqual(len(self.tools), 82)
        self.assertEqual({tool.name for tool in self.tools}, expected_tools)
        definitions = []
        for folder, module in self.modules.items():
            self.assertIs(module.mcp, self.orchestrator.mcp)
            definitions.extend(
                name for name, function in inspect.getmembers(module, inspect.isfunction)
                if function.__module__ == module.__name__
            )
        self.assertEqual(len(definitions), len(set(definitions)))
        self.assertEqual(set(definitions), expected)
        compatibility = importlib.import_module("presentation.mcp.tools")
        self.assertIs(compatibility.mcp, self.orchestrator.mcp)
        self.assertEqual(len(asyncio.run(compatibility.mcp.list_tools())), 82)

    def test_cu17_report_tool_is_read_only_and_returns_typed_dto(self):
        tool = next(tool for tool in self.tools if tool.name == "generar_reporte_cu17")
        self.assertIs(tool.annotations.readOnlyHint, True)
        self.assertIs(tool.annotations.destructiveHint, False)
        self.assertIsNotNone(tool.output_schema)
        self.assertEqual(
            set(tool.parameters["properties"]),
            {"desde", "hasta", "granularidad", "limit"},
        )

    def test_vector_tools_are_registered_read_only_with_typed_results(self):
        vector_tools = {tool.name: tool for tool in self.tools if tool.name in VECTOR_TOOLS}
        self.assertEqual(set(vector_tools), VECTOR_TOOLS)
        for name, tool in vector_tools.items():
            with self.subTest(tool=name):
                self.assertIs(tool.annotations.readOnlyHint, True)
                self.assertIs(tool.annotations.destructiveHint, False)
                if name in IMAGE_DISPLAY_TOOLS:
                    self.assertIsNone(tool.output_schema)
                else:
                    self.assertIsNotNone(tool.output_schema)

    def test_hybrid_tool_has_typed_read_only_contract(self):
        tool = next(tool for tool in self.tools if tool.name == "buscar_documentos_hibrida")
        self.assertIs(tool.annotations.readOnlyHint, True)
        self.assertIs(tool.annotations.destructiveHint, False)
        self.assertIsNotNone(tool.output_schema)
        self.assertEqual(
            set(tool.parameters["properties"]),
            {
                "query",
                "limit",
                "estrategia_chunking",
                "vehiculo_id",
                "estacion_id",
                "tipo_dano_relacionado",
                "tipo_documento",
                "modalidad",
            },
        )

    def test_image_search_tools_return_native_images_and_limit_payloads(self):
        image_search_tools = {
            tool.name: tool
            for tool in self.tools
            if tool.name in IMAGE_DISPLAY_TOOLS
        }
        self.assertEqual(set(image_search_tools), IMAGE_DISPLAY_TOOLS)
        for name, tool in image_search_tools.items():
            with self.subTest(tool=name):
                self.assertIsNone(tool.output_schema)
                self.assertEqual(tool.parameters["properties"]["limit"]["maximum"], 3)
                self.assertEqual(tool.parameters["properties"]["limit"]["default"], 3)

    def test_text_by_image_keeps_typed_text_results_without_images(self):
        tool = next(tool for tool in self.tools if tool.name == "buscar_texto_por_imagen")
        self.assertIsNotNone(tool.output_schema)
        self.assertEqual(tool.parameters["properties"]["limit"]["maximum"], 3)
        self.assertEqual(tool.parameters["properties"]["limit"]["default"], 3)

    def test_rag_tool_is_registered_read_only_with_typed_result(self):
        tool = next(tool for tool in self.tools if tool.name == "responder_pregunta_rag")
        self.assertIs(tool.annotations.readOnlyHint, True)
        self.assertIs(tool.annotations.destructiveHint, False)
        self.assertIsNotNone(tool.output_schema)
        self.assertEqual(
            set(tool.parameters["properties"]),
            {
                "pregunta",
                "limit_documentos",
                "limit_imagenes",
                "estrategia_chunking",
                "modalidad",
                "tipo_documento",
            },
        )

    def test_rag_comparison_tool_is_registered_read_only_with_typed_result(self):
        tool = next(
            tool for tool in self.tools if tool.name == "comparar_estrategias_rag"
        )
        self.assertIs(tool.annotations.readOnlyHint, True)
        self.assertIs(tool.annotations.destructiveHint, False)
        self.assertIsNotNone(tool.output_schema)
        self.assertEqual(
            set(tool.parameters["properties"]),
            {"pregunta", "limit_documentos", "modalidad", "tipo_documento"},
        )

    def test_evaluated_vector_search_tool_is_write_enabled_with_typed_result(self):
        tool = next(
            tool for tool in self.tools if tool.name == "buscar_documentos_y_evaluar"
        )
        self.assertIs(tool.annotations.readOnlyHint, False)
        self.assertIs(tool.annotations.destructiveHint, False)
        self.assertIsNotNone(tool.output_schema)
        self.assertEqual(
            set(tool.parameters["properties"]),
            {
                "query",
                "limit",
                "estrategia_chunking",
                "vehiculo_id",
                "estacion_id",
                "tipo_dano_relacionado",
                "tipo_documento",
                "modalidad",
            },
        )

    def test_all_tools_delegate_the_original_dto_and_id_to_the_service(self):
        for folder, module, tool in self.controller_tools():
            with self.subTest(tool=tool.name):
                service = MagicMock(spec=[tool.name])
                method = getattr(service, tool.name)
                arguments = tool_arguments(folder, tool.fn)
                if tool.name == "consultar_usuarios" or tool.name.startswith("listar_"):
                    expected = [output_example(folder)]
                elif tool.name.startswith("eliminar_"):
                    expected = {"deleted": True}
                else:
                    expected = output_example(folder)
                method.return_value = True if tool.name.startswith("eliminar_") else expected
                with patch.object(module, f"{folder}_service", service):
                    actual = tool.fn(**arguments)
                if tool.name.startswith("eliminar_"):
                    self.assertIs(type(actual.model_dump()["deleted"]), bool)
                    actual = actual.model_dump()
                self.assertEqual(actual, expected)
                method.assert_called_once_with(
                    *(value for name, value in arguments.items() if name not in {"limit", "offset"}),
                    **{name: arguments[name] for name in ("limit", "offset") if name in arguments},
                )
                if "dto" in arguments:
                    self.assertIs(method.call_args.args[-1], arguments["dto"])

    def test_missing_resources_raise_tool_error(self):
        for folder, module, tool in self.controller_tools():
            if not tool.name.startswith(("obtener_", "actualizar_", "eliminar_")):
                continue
            with self.subTest(tool=tool.name):
                service = MagicMock(spec=[tool.name])
                getattr(service, tool.name).return_value = (
                    False if tool.name.startswith("eliminar_") else None
                )
                with patch.object(module, f"{folder}_service", service):
                    with self.assertRaises(ToolError) as caught:
                        tool.fn(**tool_arguments(folder, tool.fn))
                self.assertTrue(str(caught.exception).strip())

    def test_all_tools_expose_controlled_errors_and_sanitize_unexpected_errors(self):
        sensitive = "mongodb://admin:secret@private-host/database"
        for folder, module, tool in self.controller_tools():
            for error in (ValueError("controlled"), RuntimeError(sensitive), RuntimeError()):
                with self.subTest(tool=tool.name, error=repr(error)):
                    service = MagicMock(spec=[tool.name])
                    getattr(service, tool.name).side_effect = error
                    with patch.object(module, f"{folder}_service", service), patch(
                        "presentation.mcp.errors.logger"
                    ):
                        with self.assertRaises(ToolError) as caught:
                            tool.fn(**tool_arguments(folder, tool.fn))
                    message = str(caught.exception)
                    self.assertTrue(message.strip())
                    if isinstance(error, ValueError):
                        self.assertIn("controlled", message)
                    else:
                        self.assertNotIn(sensitive, message)
                        self.assertNotIn("secret", message)

    def test_existing_tool_errors_are_not_rewrapped(self):
        for folder, module, tool in self.controller_tools():
            with self.subTest(tool=tool.name):
                error = ToolError("controlled tool failure")
                service = MagicMock(spec=[tool.name])
                getattr(service, tool.name).side_effect = error
                with patch.object(module, f"{folder}_service", service):
                    with self.assertRaises(ToolError) as caught:
                        tool.fn(**tool_arguments(folder, tool.fn))
                self.assertIs(caught.exception, error)

    def test_contracts_and_descriptions_come_from_current_dtos(self):
        for folder, _, tool in self.controller_tools():
            with self.subTest(tool=tool.name):
                self.assertTrue(tool.description.strip())
                self.assertFalse(inspect.iscoroutinefunction(tool.fn))
                self.assertIsNotNone(tool.output_schema)
                self.assertIsNot(inspect.signature(tool.fn).return_annotation,
                                 inspect.Signature.empty)
                read_only = tool.name.startswith(("listar_", "obtener_", "consultar_"))
                self.assertIs(tool.annotations.readOnlyHint, read_only)
                if read_only:
                    self.assertIn(tool.annotations.destructiveHint, (None, False))
                else:
                    self.assertIs(tool.annotations.destructiveHint,
                                  tool.name.startswith(("actualizar_", "eliminar_")))
                parameters = inspect.signature(tool.fn).parameters
                self.assertEqual(set(tool.parameters["properties"]), set(parameters))
                if tool.name.startswith("crear_"):
                    self.assertEqual(set(parameters), {"dto"})
                    self.assertIs(parameters["dto"].annotation, get_dto(folder, "entrada"))
                if tool.name.startswith("actualizar_"):
                    self.assertIs(parameters["dto"].annotation, get_dto(folder, "update"))
                    self.assertEqual(len(tool.parameters["required"]), 2)
                if tool.name.startswith(("listar_", "consultar_")):
                    result_schema = tool.output_schema["properties"]["result"]
                    self.assertEqual(result_schema["type"], "array")
                    self.assertEqual(result_schema["items"]["type"], "object")
                    self.assertIn("_id", result_schema["items"]["properties"])
                    self.assertEqual(parameters["limit"].default, 100)
                    self.assertEqual(parameters["offset"].default, 0)
                    self.assertEqual(tool.parameters["properties"]["limit"]["default"], 100)
                    self.assertEqual(tool.parameters["properties"]["offset"]["default"], 0)
                    self.assertEqual(tool.parameters.get("required", []),
                                     ["query"] if tool.name.startswith("consultar_") else [])

    def test_explicit_pagination_is_forwarded_to_the_service(self):
        for folder, module, tool in self.controller_tools():
            if not tool.name.startswith(("listar_", "consultar_")):
                continue
            with self.subTest(tool=tool.name):
                service = MagicMock(spec=[tool.name])
                method = getattr(service, tool.name)
                method.return_value = []
                arguments = tool_arguments(folder, tool.fn)
                arguments.update(limit=3, offset=2)
                with patch.object(module, f"{folder}_service", service):
                    self.assertEqual(tool.fn(**arguments), [])
                method.assert_called_once_with(
                    *((arguments["query"],) if "query" in arguments else ()), limit=3, offset=2
                )

    def test_controllers_do_not_import_data_or_implement_persistence(self):
        for folder, module in self.modules.items():
            with self.subTest(controller=folder):
                tree = ast.parse(inspect.getsource(module))
                for node in ast.walk(tree):
                    if isinstance(node, ast.ImportFrom):
                        self.assertFalse((node.module or "").startswith("data"))
                    if isinstance(node, ast.Import):
                        self.assertFalse(any(alias.name.startswith(("data", "pymongo", "bson"))
                                             for alias in node.names))
                    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                        self.assertNotIn(node.func.attr, {"toEntity", "toResumen", "findById",
                                                         "findAll", "insert_one", "replace_one",
                                                         "obtenerSiguienteId"})
        directory = Path(__file__).resolve().parents[1] / "presentation" / "mcp"
        self.assertEqual(list(directory.glob("*_tools.py")), [])


if __name__ == "__main__":
    unittest.main()
