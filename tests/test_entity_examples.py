import json
import unittest
from dataclasses import MISSING, fields, is_dataclass
from datetime import datetime
from pathlib import Path
from types import UnionType
from typing import Literal, get_args, get_origin, get_type_hints

from models.entity.conductor_entity import ConductorEntity
from models.entity.consulta_entity import ConsultaEntity
from models.entity.documento_chunk_entity import DocumentoChunkEntity
from models.entity.documento_original_entity import DocumentoOriginalEntity
from models.entity.embebidos.tarifa_entity import TarifaEntity
from models.entity.estacion_entity import EstacionEntity
from models.entity.evaluacion_entity import EvaluacionEntity
from models.entity.imagen_entity import ImagenEntity
from models.entity.mantenimiento_entity import MantenimientoEntity
from models.entity.mecanico_entity import MecanicoEntity
from models.entity.recarga_entity import RecargaEntity
from models.entity.resumenes.tarjeta_resumen import TarjetaResumen
from models.entity.ruta_entity import RutaEntity
from models.entity.tarjeta_entity import TarjetaEntity
from models.entity.turno_entity import TurnoEntity
from models.entity.uso_tarjeta_entity import UsoTarjetaEntity
from models.entity.usuario_entity import UsuarioEntity
from models.entity.vehiculo_entity import VehiculoEntity
from models.entity.vendedor_entity import VendedorEntity


EXAMPLES = Path(__file__).resolve().parents[1] / "Ejemplos Documentos"
ENTITIES = {
    "Conductores": ConductorEntity,
    "Consultas": ConsultaEntity,
    "Chunks_Documentos": DocumentoChunkEntity,
    "Documentos_Originales": DocumentoOriginalEntity,
    "Estaciones": EstacionEntity,
    "Evaluaciones": EvaluacionEntity,
    "Imagenes": ImagenEntity,
    "Mantenimientos": MantenimientoEntity,
    "Mecanicos": MecanicoEntity,
    "Recargas": RecargaEntity,
    "Rutas": RutaEntity,
    "Tarjetas": TarjetaEntity,
    "Turnos": TurnoEntity,
    "Uso_Tarjeta": UsoTarjetaEntity,
    "Usuarios": UsuarioEntity,
    "Vehiculos": VehiculoEntity,
    "Vendedores": VendedorEntity,
}


class EntityExamplesTest(unittest.TestCase):
    def build_entity(self, annotation, value):
        origin = get_origin(annotation)
        if origin is UnionType:
            for variant in get_args(annotation):
                try:
                    return self.build_entity(variant, value)
                except (AssertionError, TypeError, ValueError):
                    pass
            self.fail(f"No variant of {annotation} matches {value!r}")
        if origin is list:
            self.assertIsInstance(value, list)
            return [self.build_entity(get_args(annotation)[0], item) for item in value]
        if origin is Literal:
            self.assertIn(value, get_args(annotation))
            return value
        if is_dataclass(annotation):
            self.assertIsInstance(value, dict)
            declared = {field.name: field for field in fields(annotation)}
            self.assertFalse(value.keys() - declared.keys())
            required = {
                name for name, field in declared.items()
                if field.default is MISSING and field.default_factory is MISSING
            }
            self.assertFalse(required - value.keys())
            hints = get_type_hints(annotation)
            return annotation(**{
                name: self.build_entity(hints[name], item)
                for name, item in value.items()
            })
        if annotation is datetime:
            self.assertEqual(set(value), {"$date"})
            return datetime.fromisoformat(value["$date"].replace("Z", "+00:00"))
        if annotation is float:
            self.assertIn(type(value), (int, float))
            return float(value)
        self.assertIs(type(value), annotation)
        return value

    def test_all_examples_have_entities(self):
        self.assertEqual({path.stem for path in EXAMPLES.glob("*.json")}, set(ENTITIES))

    def test_tarifas_are_embedded_entities(self):
        self.assertEqual(get_type_hints(RutaEntity)["tarifas"], list[TarifaEntity])
        self.assertEqual(TarifaEntity.__module__, "models.entity.embebidos.tarifa_entity")

    def test_tipo_usuario_is_a_string_attribute(self):
        for entity in (TarifaEntity, TarjetaEntity, TarjetaResumen):
            with self.subTest(entity=entity.__name__):
                self.assertIs(get_type_hints(entity)["tipo_usuario"], str)

    def test_example_attributes_and_nested_types(self):
        for name, entity in ENTITIES.items():
            with (EXAMPLES / f"{name}.json").open(encoding="utf-8-sig") as source:
                document = json.load(source)
            documents = document if isinstance(document, list) else [document]
            for index, document in enumerate(documents):
                with self.subTest(document=name, index=index):
                    self.assertIsInstance(self.build_entity(entity, document), entity)

    def test_document_schemas_match_entities_and_chunk_document_ids(self):
        document_entities = {
            "Documentos_Originales": DocumentoOriginalEntity,
            "Chunks_Documentos": DocumentoChunkEntity,
        }
        examples_by_name = {}
        for name, entity in document_entities.items():
            with (EXAMPLES / f"{name}.json").open(encoding="utf-8-sig") as source:
                example = json.load(source)
            examples = example if isinstance(example, list) else [example]
            examples_by_name[name] = examples

            schema_path = EXAMPLES.parent / "Schema validation rules" / f"{name}.json"
            with schema_path.open(encoding="utf-8-sig") as source:
                schema = json.load(source)["$jsonSchema"]
            entity_fields = {field.name for field in fields(entity)}
            with self.subTest(schema=name):
                self.assertEqual(set(schema["properties"]), entity_fields)
                self.assertEqual(set(schema["required"]), entity_fields)

        original_doc_ids = {
            document["doc_id"] for document in examples_by_name["Documentos_Originales"]
        }
        chunk_doc_ids = {
            chunk["doc_id"] for chunk in examples_by_name["Chunks_Documentos"]
        }
        self.assertTrue(chunk_doc_ids <= original_doc_ids)

    def test_consulta_and_evaluacion_schemas_match_entity_fields(self):
        for name in ("Consultas", "Evaluaciones"):
            entity = ENTITIES[name]
            schema_path = EXAMPLES.parent / "Schema validation rules" / f"{name}.json"
            with schema_path.open(encoding="utf-8-sig") as source:
                schema = json.load(source)["$jsonSchema"]
            with self.subTest(schema=name):
                self.assertEqual(
                    set(schema["properties"]),
                    {field.name for field in fields(entity)},
                )
                self.assertTrue(set(schema["required"]) <= set(schema["properties"]))


if __name__ == "__main__":
    unittest.main()
