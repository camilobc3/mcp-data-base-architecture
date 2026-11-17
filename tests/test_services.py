import importlib
import inspect
import json
import unittest
from copy import deepcopy
from contextlib import ExitStack
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from pydantic import ValidationError

from test_dto_contracts import get_dto, load_example


EXAMPLES = {
    "usuario": "Usuarios", "vendedor": "Vendedores", "conductor": "Conductores",
    "mecanico": "Mecanicos", "estacion": "Estaciones", "vehiculo": "Vehiculos",
    "ruta": "Rutas", "tarjeta": "Tarjetas", "recarga": "Recargas",
    "uso_tarjeta": "Uso_Tarjeta", "turno": "Turnos", "mantenimiento": "Mantenimientos",
}
REFERENCES = {
    "tarjeta": ("usuario",), "recarga": ("tarjeta", "vendedor", "estacion"),
    "uso_tarjeta": ("tarjeta", "estacion", "torniquete"),
    "turno": ("conductor", "vehiculo", "ruta"),
    "mantenimiento": ("vehiculo", "mecanico"),
}
PLURALS = {"estacion": "estaciones", "conductor": "conductores", "vendedor": "vendedores"}


def memory_repository(name, documents=()):
    """Copy on both boundaries so snapshots cannot alias their source documents."""
    repo = MagicMock(spec=["collection", "create", "findAll", "findById", "update",
                           "delete", "query"])
    repo.collection = SimpleNamespace(name=f"migration_custom_{name}")
    stored = {document["_id"]: deepcopy(document) for document in documents}

    def create(document):
        if document["_id"] in stored:
            raise AssertionError("Duplicate test ID")
        stored[document["_id"]] = deepcopy(document)
        return deepcopy(document)

    def update(entity_id, document):
        if entity_id not in stored:
            return None
        if document["_id"] != entity_id:
            raise AssertionError("Update changed the ID")
        stored[entity_id] = deepcopy(document)
        return deepcopy(document)

    def query(expression, limit=100, offset=0):
        if name != "usuario":
            raise AssertionError("Only Usuario uses repository queries")
        key, value = next(iter(json.loads(expression).items()))
        return deepcopy([doc for doc in stored.values()
                         if doc.get(key) == value][offset:offset + limit])

    repo.create.side_effect = create
    repo.findAll.side_effect = lambda limit=100, offset=0: deepcopy(list(stored.values())[offset:offset + limit])
    repo.findById.side_effect = lambda entity_id: deepcopy(stored.get(entity_id))
    repo.update.side_effect = update
    repo.delete.side_effect = lambda entity_id: stored.pop(entity_id, None) is not None
    repo.query.side_effect = query
    return repo


class ServicesTest(unittest.TestCase):
    def setUp(self):
        self.documents = {}
        for folder, example in EXAMPLES.items():
            loaded = load_example(example)
            self.documents[folder] = loaded if isinstance(loaded, list) else [loaded]
        # Examples are independent documents; clone real sources for referenced IDs.
        for folder, references in REFERENCES.items():
            for reference in references:
                if reference == "torniquete":
                    continue
                snapshot = self.documents[folder][0]
                if folder == "uso_tarjeta" and reference == "estacion":
                    entity_id = snapshot["torniquete"]["estacion_id"]
                else:
                    entity_id = snapshot[reference][f"{reference}_id"]
                sources = self.documents[reference]
                if not any(doc["_id"] == entity_id for doc in sources):
                    sources.append({**deepcopy(sources[0]), "_id": entity_id})
        for route in self.documents["ruta"]:
            for leg in route["trayectos"]:
                if not any(doc["_id"] == leg["estacion_id"] for doc in self.documents["estacion"]):
                    clone = deepcopy(self.documents["estacion"][0])
                    clone.update(_id=leg["estacion_id"], torniquetes=[])
                    self.documents["estacion"].append(clone)
        self.related = {folder: memory_repository(folder, docs)
                        for folder, docs in self.documents.items()}

    def payload(self, folder):
        document = deepcopy(self.documents[folder][0])
        document.pop("_id")
        if folder == "uso_tarjeta":
            document["estacion_id"] = document["torniquete"]["estacion_id"]
        for reference in REFERENCES.get(folder, ()):
            if folder == "uso_tarjeta" and reference == "estacion":
                continue
            snapshot = document.pop(reference)
            document[f"{reference}_id"] = snapshot[f"{reference}_id"]
        if folder == "ruta":
            for leg in document["trayectos"]:
                leg.pop("nombre_estacion")
        return document

    def service(self, folder):
        module = importlib.import_module(f"business.{folder}_service")
        name = "".join(part.title() for part in folder.split("_")) + "Service"
        service_type = getattr(module, name)
        repo = memory_repository(folder)
        counter = MagicMock(spec=["obtenerSiguienteId"])
        counter.obtenerSiguienteId.return_value = 900001
        dependencies = {
            parameter: self.related[parameter.removesuffix("_repository")]
            for parameter in inspect.signature(service_type).parameters
            if parameter.endswith("_repository")
        }
        return service_type(repo, counter, **dependencies), repo, counter, dependencies

    def methods(self, service, folder):
        plural = "usos_tarjeta" if folder == "uso_tarjeta" else PLURALS.get(folder, folder + "s")
        names = (f"crear_{folder}", f"listar_{plural}", f"obtener_{folder}",
                 f"actualizar_{folder}", f"eliminar_{folder}")
        return tuple(getattr(service, name) for name in names)

    def test_all_12_services_import_and_crud_without_mongo(self):
        changes = {
            "usuario": ("nombre", "Usuario migrado"), "vendedor": ("nombre", "Vendedor migrado"),
            "conductor": ("nombre", "Conductor migrado"), "mecanico": ("nombre", "Mecanico migrado"),
            "estacion": ("nombre", "Estacion migrada"), "vehiculo": ("placa_o_identificador", "MIG-123"),
            "ruta": ("nombre", "Ruta migrada"), "tarjeta": ("saldo", 12345.0),
            "recarga": ("monto", 54321.0), "uso_tarjeta": ("saldo_resultante", 7654.0),
        }
        for folder in EXAMPLES:
            with self.subTest(service=folder):
                service, repo, counter, _ = self.service(folder)
                create, listing, get, update, delete = self.methods(service, folder)
                payload = self.payload(folder)
                self.assertEqual(listing(), [])
                created = create(get_dto(folder, "entrada").model_validate(payload))
                self.assertIsInstance(created, get_dto(folder, "salida"))
                expected = created.model_dump(by_alias=True)
                self.assertEqual(expected["_id"], 900001)
                counter.obtenerSiguienteId.assert_called_once_with(repo.collection.name)
                self.assertEqual(repo.findById(900001), expected)
                self.assertEqual(get(900001), created)
                self.assertEqual(listing(), [created])
                counter.reset_mock()
                if folder in changes:
                    field, value = changes[folder]
                    payload[field] = value
                elif folder == "turno":
                    payload["fechahorafin"] = payload["fechahorafin"].replace(hour=14)
                else:
                    payload["descripcion"] = "Mantenimiento migrado"
                replacement = get_dto(folder, "update").model_validate(payload)
                updated = update(900001, replacement)
                self.assertIsInstance(updated, get_dto(folder, "salida"))
                stored_update = updated.model_dump(by_alias=True)
                self.assertEqual(stored_update["_id"], 900001)
                self.assertNotEqual(updated, created)
                self.assertEqual(repo.findById(900001), stored_update)
                self.assertEqual(get(900001), updated)
                self.assertEqual(listing(), [updated])
                self.assertIsNone(get(-1))
                missing = update(-1, replacement)
                self.assertIsNone(missing)
                self.assertTrue(delete(900001))
                self.assertFalse(delete(900001))
                self.assertIsNone(get(900001))
                self.assertEqual(listing(), [])
                counter.obtenerSiguienteId.assert_not_called()

    def test_full_update_inherits_input_and_requires_same_fields_all_12(self):
        for folder in EXAMPLES:
            with self.subTest(model=folder):
                entrada, update = get_dto(folder, "entrada"), get_dto(folder, "update")
                self.assertTrue(issubclass(update, entrada))
                required = {name for name, field in entrada.model_fields.items() if field.is_required()}
                self.assertEqual(required, {name for name, field in update.model_fields.items() if field.is_required()})
                payload = self.payload(folder)
                update.model_validate(payload)
                for field in required:
                    with self.subTest(missing=field), self.assertRaises(ValidationError):
                        update.model_validate({key: value for key, value in payload.items() if key != field})

    def test_all_12_service_lists_apply_pagination(self):
        for folder in EXAMPLES:
            with self.subTest(service=folder):
                service, repo, _, _ = self.service(folder)
                create, listing, _, _, _ = self.methods(service, folder)
                created = create(get_dto(folder, "entrada").model_validate(self.payload(folder)))
                document = repo.findById(900001)
                for entity_id in range(900002, 900102):
                    repo.create({**document, "_id": entity_id})
                self.assertEqual(len(listing()), 100)
                repo.findAll.assert_called_with(limit=100, offset=0)
                page = listing(limit=2, offset=1)
                self.assertEqual([item.model_dump(by_alias=True)["_id"] for item in page],
                                 [900002, 900003])
                repo.findAll.assert_called_with(limit=2, offset=1)
                self.assertEqual(listing(limit=1, offset=0), [created])
                self.assertEqual(listing(limit=2, offset=101), [])

    def test_usuario_query_applies_pagination(self):
        service, repo, _, _ = self.service("usuario")
        created = service.crear_usuario(get_dto("usuario", "entrada").model_validate(self.payload("usuario")))
        document = repo.findById(900001)
        for entity_id in range(900002, 900102):
            repo.create({**document, "_id": entity_id})
        expression = json.dumps({"nombre": created.nombre})
        self.assertEqual(len(service.consultar_usuarios(expression)), 100)
        repo.query.assert_called_with(expression, limit=100, offset=0)
        page = service.consultar_usuarios(expression, limit=2, offset=1)
        self.assertEqual([item.model_dump(by_alias=True)["_id"] for item in page],
                         [900002, 900003])
        repo.query.assert_called_with(expression, limit=2, offset=1)
        self.assertEqual(service.consultar_usuarios(expression, limit=2, offset=101), [])

    def test_missing_references_fail_before_counter_or_write(self):
        for folder in ("tarjeta", "recarga", "uso_tarjeta", "turno", "mantenimiento", "ruta"):
            references = ("estacion",) if folder == "ruta" else REFERENCES[folder]
            for reference in references:
                with self.subTest(service=folder, reference=reference):
                    service, repo, counter, _ = self.service(folder)
                    payload = self.payload(folder)
                    if folder == "ruta":
                        payload["trayectos"][0]["estacion_id"] = -1
                    else:
                        payload[f"{reference}_id"] = -1
                    with self.assertRaises(ValueError):
                        self.methods(service, folder)[0](get_dto(folder, "entrada").model_validate(payload))
                    counter.obtenerSiguienteId.assert_not_called()
                    repo.create.assert_not_called()
                    repo.update.assert_not_called()

    def test_torniquete_requires_exactly_one_match_in_selected_station(self):
        for count in (0, 2):
            with self.subTest(matches=count):
                service, repo, counter, _ = self.service("uso_tarjeta")
                payload = self.payload("uso_tarjeta")
                station = deepcopy(next(doc for doc in self.documents["estacion"]
                                        if doc["_id"] == payload["estacion_id"]))
                turnstile = next(item for item in station["torniquetes"]
                                 if item["torniquete_id"] == payload["torniquete_id"])
                station["torniquetes"] = [deepcopy(turnstile) for _ in range(count)]
                self.related["estacion"].update(station["_id"], station)
                with self.assertRaises(ValueError):
                    service.crear_uso_tarjeta(get_dto("uso_tarjeta", "entrada").model_validate(payload))
                counter.obtenerSiguienteId.assert_not_called()
                repo.create.assert_not_called()
                service.estacion_repository.query.assert_not_called()

    def test_same_torniquete_id_in_another_station_is_allowed(self):
        service, _, _, _ = self.service("uso_tarjeta")
        payload = self.payload("uso_tarjeta")
        station = self.related["estacion"].findById(payload["estacion_id"])
        other_station = {**deepcopy(station), "_id": 999999}
        self.related["estacion"].create(other_station)
        result = service.crear_uso_tarjeta(get_dto("uso_tarjeta", "entrada").model_validate(payload))
        self.assertEqual(result.torniquete.estacion_id, payload["estacion_id"])
        self.assertEqual(result.torniquete.torniquete_id, payload["torniquete_id"])
        service.estacion_repository.query.assert_not_called()

    def test_reads_use_stored_snapshots_without_related_queries(self):
        for folder in ("tarjeta", "recarga", "uso_tarjeta", "turno", "mantenimiento", "ruta"):
            with self.subTest(service=folder):
                service, _, _, dependencies = self.service(folder)
                create, listing, get, _, _ = self.methods(service, folder)
                created = create(get_dto(folder, "entrada").model_validate(self.payload(folder)))
                with ExitStack() as stack:
                    blocked = []
                    for related in dependencies.values():
                        for name in ("findById", "findAll", "query"):
                            blocked.append(stack.enter_context(patch.object(
                                related, name, side_effect=AssertionError("Snapshot read queried original source"))))
                    self.assertEqual(get(900001), created)
                    self.assertEqual(listing(), [created])
                    for method in blocked:
                        method.assert_not_called()

    def test_tarjeta_update_refreshes_user_but_reads_keep_history(self):
        service, repo, counter, _ = self.service("tarjeta")
        payload = self.payload("tarjeta")
        created = service.crear_tarjeta(get_dto("tarjeta", "entrada").model_validate(payload))
        user = self.related["usuario"].findById(payload["usuario_id"])
        user["nombre"] = "Nombre actual"
        self.related["usuario"].update(user["_id"], user)
        self.assertEqual(service.obtener_tarjeta(900001), created)
        self.assertEqual(service.listar_tarjetas(), [created])
        counter.reset_mock()
        updated = service.actualizar_tarjeta(900001, get_dto("tarjeta", "update").model_validate(payload))
        self.assertEqual(updated.usuario.nombre, "Nombre actual")
        self.assertNotEqual(created.usuario.nombre, updated.usuario.nombre)
        self.assertEqual(repo.findById(900001)["usuario"]["nombre"], "Nombre actual")
        user["nombre"] = "Cambio posterior"
        self.related["usuario"].update(user["_id"], user)
        self.assertEqual(service.obtener_tarjeta(900001), updated)
        self.assertEqual(service.listar_tarjetas(), [updated])
        counter.obtenerSiguienteId.assert_not_called()

    def test_vehicle_identifier_comes_from_source_on_create_and_update(self):
        for folder in ("turno", "mantenimiento"):
            with self.subTest(service=folder):
                service, repo, counter, _ = self.service(folder)
                payload = self.payload(folder)
                source = self.related["vehiculo"].findById(payload["vehiculo_id"])
                create, listing, get, update, _ = self.methods(service, folder)
                for identifier in ("SOURCE-001", "SOURCE-002"):
                    source["placa_o_identificador"] = identifier
                    self.related["vehiculo"].update(source["_id"], source)
                    if identifier == "SOURCE-001":
                        result = create(get_dto(folder, "entrada").model_validate(payload))
                        counter.reset_mock()
                    else:
                        result = update(900001, get_dto(folder, "update").model_validate(payload))
                    self.assertEqual(result.vehiculo.placa_o_identificador, identifier)
                    self.assertEqual(repo.findById(900001)["vehiculo"]["placa_o_identificador"], identifier)
                self.assertEqual(get(900001), result)
                self.assertEqual(listing(), [result])
                counter.obtenerSiguienteId.assert_not_called()

    def test_ruta_preserves_leg_order_and_data_with_resolved_station_names(self):
        service, _, _, _ = self.service("ruta")
        payload = self.payload("ruta")
        leg = payload["trayectos"][0]
        station = deepcopy(self.documents["estacion"][0])
        station.update(_id=999, nombre="Otra estacion", torniquetes=[])
        self.related["estacion"].create(station)
        payload["trayectos"] = [
            {**leg, "orden": 2, "estacion_id": 999, "distancia_cumulada": 8.5, "es_terminal": False},
            {**leg, "orden": 1},
        ]
        result = service.crear_ruta(get_dto("ruta", "entrada").model_validate(payload))
        for supplied, output in zip(payload["trayectos"], result.trayectos, strict=True):
            self.assertEqual(output.model_dump(exclude={"nombre_estacion"}), supplied)
            self.assertEqual(output.nombre_estacion, self.related["estacion"].findById(supplied["estacion_id"])["nombre"])

if __name__ == "__main__":
    unittest.main()
