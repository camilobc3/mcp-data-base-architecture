import importlib
import inspect
import json
import unittest
from dataclasses import fields, is_dataclass
from datetime import datetime
from pathlib import Path

from pydantic import ValidationError

from models.dto.common_dto import DTOBase
from models.dto.recarga.recarga_entrada_dto import RecargaEntradaDTO
from models.dto.ruta.ruta_entrada_dto import RutaEntradaDTO
from models.dto.tarifa.tarifa_entrada_dto import TarifaEntradaDTO
from models.dto.tarjeta.tarjeta_entrada_dto import TarjetaEntradaDTO
from models.dto.tarjeta.tarjeta_salida_dto import TarjetaSalidaDTO
from models.dto.usuario.usuario_resumen_dto import UsuarioResumenDTO
from models.entity.resumenes.usuario_resumen import UsuarioResumen
from models.entity.tarjeta_entity import TarjetaEntity


ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = {
    "Conductores": "conductor",
    "Consultas": "consulta",
    "Chunks_Documentos": "documento_chunk",
    "Documentos_Originales": "documento_original",
    "Estaciones": "estacion",
    "Evaluaciones": "evaluacion",
    "Imagenes": "imagen",
    "Mantenimientos": "mantenimiento",
    "Mecanicos": "mecanico",
    "Recargas": "recarga",
    "Rutas": "ruta",
    "Tarjetas": "tarjeta",
    "Turnos": "turno",
    "Uso_Tarjeta": "uso_tarjeta",
    "Usuarios": "usuario",
    "Vehiculos": "vehiculo",
    "Vendedores": "vendedor",
}


def load_example(name):
    def parse_date(value):
        if set(value) == {"$date"}:
            return datetime.fromisoformat(value["$date"].replace("Z", "+00:00"))
        return value

    with (ROOT / "Ejemplos Documentos" / f"{name}.json").open(encoding="utf-8-sig") as source:
        return json.load(source, object_hook=parse_date)


def get_dto(folder, suffix):
    module = importlib.import_module(f"models.dto.{folder}.{folder}_{suffix}_dto")
    return next(
        model for _, model in inspect.getmembers(module, inspect.isclass)
        if model.__module__ == module.__name__ and issubclass(model, DTOBase)
    )


class DTOContractsTest(unittest.TestCase):
    def test_every_entity_has_input_output_and_matching_summary(self):
        for path in (ROOT / "models" / "entity").rglob("*.py"):
            if path.parent.name in {"busqueda_vectorial", "reporte_cu17"}:
                # These are projected read models, not persisted domain entities.
                continue
            module = importlib.import_module(".".join(path.relative_to(ROOT).with_suffix("").parts))
            for _, entity in inspect.getmembers(module, inspect.isclass):
                if entity.__module__ != module.__name__ or not is_dataclass(entity):
                    continue
                folder = path.stem.removesuffix("_entity").removesuffix("_resumen")
                with self.subTest(entity=entity.__name__):
                    get_dto(folder, "entrada").model_json_schema()
                    suffix = "resumen" if path.parent.name == "resumenes" else "salida"
                    output = get_dto(folder, suffix)
                    self.assertEqual(
                        {field.alias or name for name, field in output.model_fields.items()},
                        {field.name for field in fields(entity)},
                    )
                    output.model_json_schema()
                    self.assertEqual(output.model_config["extra"], "forbid")

    def test_outputs_accept_all_document_examples(self):
        for name, folder in EXAMPLES.items():
            example = load_example(name)
            documents = example if isinstance(example, list) else [example]
            output = get_dto(folder, "salida")
            for index, document in enumerate(documents):
                with self.subTest(document=name, index=index):
                    result = output.model_validate(document)
                    serialized = result.model_dump(by_alias=True, exclude_unset=True)
                    self.assertEqual(serialized, document)

    def test_tarjeta_accepts_user_id_and_returns_user_summary(self):
        document = load_example("Tarjetas")
        user = document.pop("usuario")
        document.pop("_id")
        request = TarjetaEntradaDTO(usuario_id=user["usuario_id"], **document)
        self.assertEqual(request.usuario_id, user["usuario_id"])
        with self.assertRaises(ValidationError):
            TarjetaEntradaDTO(usuario=user, **document)
        entity = TarjetaEntity(_id=1, usuario=UsuarioResumen(**user), **document)
        response = TarjetaSalidaDTO.model_validate(entity)
        self.assertIsInstance(response.usuario, UsuarioResumenDTO)
        self.assertEqual(response.usuario.nombre, user["nombre"])
        self.assertEqual(response.model_dump(by_alias=True)["_id"], 1)

    def test_inputs_accept_examples_with_references_replaced_by_ids(self):
        references = {
            "tarjeta": ("usuario",),
            "recarga": ("tarjeta", "vendedor", "estacion"),
            "uso_tarjeta": ("tarjeta", "torniquete"),
            "turno": ("conductor", "vehiculo", "ruta"),
            "mantenimiento": ("vehiculo", "mecanico"),
        }
        for name, folder in EXAMPLES.items():
            example = load_example(name)
            documents = example if isinstance(example, list) else [example]
            for index, document in enumerate(documents):
                with self.subTest(document=name, index=index):
                    document.pop("_id")
                    if folder == "uso_tarjeta":
                        document["estacion_id"] = document["torniquete"]["estacion_id"]
                    for reference in references.get(folder, ()):
                        snapshot = document.pop(reference)
                        document[f"{reference}_id"] = snapshot[f"{reference}_id"]
                    if folder == "ruta":
                        for trayecto in document["trayectos"]:
                            trayecto.pop("nombre_estacion")
                    if folder == "consulta":
                        for execution in document["ejecuciones"]:
                            for result in execution["resultados"]:
                                for field, id_field in (
                                    ("chunk_ref", "documento_id"),
                                    ("imagen_ref", "imagen_id"),
                                ):
                                    if field in result:
                                        result[field] = {id_field: result[field][id_field]}
                    request = get_dto(folder, "entrada").model_validate(document)
                    self.assertEqual(request.model_dump(exclude_unset=True), document)

    def test_recarga_input_uses_only_reference_ids(self):
        document = load_example("Recargas")
        document.pop("_id")
        for name in ("tarjeta", "vendedor", "estacion"):
            reference = document.pop(name)
            document[f"{name}_id"] = reference[f"{name}_id"]
        request = RecargaEntradaDTO.model_validate(document)
        self.assertEqual(set(request.model_dump()), set(document))

    def test_ruta_accepts_nested_components_not_component_ids(self):
        document = load_example("Rutas")
        document.pop("_id")
        for trayecto in document["trayectos"]:
            trayecto.pop("nombre_estacion")
        request = RutaEntradaDTO.model_validate(document)
        self.assertIsInstance(request.tarifas[0], TarifaEntradaDTO)
        self.assertEqual(request.trayectos[0].estacion_id, document["trayectos"][0]["estacion_id"])
        invalid = {**document, "trayectos": [document["trayectos"][0]["estacion_id"]]}
        with self.assertRaises(ValidationError):
            RutaEntradaDTO.model_validate(invalid)

    def test_all_dto_modules_import_and_generate_schemas(self):
        for path in (ROOT / "models" / "dto").rglob("*_dto.py"):
            module = importlib.import_module(".".join(path.relative_to(ROOT).with_suffix("").parts))
            for _, model in inspect.getmembers(module, inspect.isclass):
                if model.__module__ == module.__name__ and issubclass(model, DTOBase):
                    with self.subTest(model=model.__name__):
                        model.model_json_schema()


if __name__ == "__main__":
    unittest.main()
