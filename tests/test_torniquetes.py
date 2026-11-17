import importlib
import unittest
from copy import deepcopy
from types import SimpleNamespace
from unittest.mock import MagicMock

from pydantic import ValidationError

from business.estacion_service import EstacionService
from business.uso_tarjeta_service import UsoTarjetaService
from models.dto.estacion.estacion_entrada_dto import EstacionEntradaDTO
from models.dto.estacion.estacion_update_dto import EstacionUpdateDTO
from models.dto.uso_tarjeta.uso_tarjeta_entrada_dto import UsoTarjetaEntradaDTO
from models.dto.uso_tarjeta.uso_tarjeta_update_dto import UsoTarjetaUpdateDTO
from test_dto_contracts import load_example


class TorniquetesTest(unittest.TestCase):
    def setUp(self):
        document = load_example("Uso_Tarjeta")
        document.pop("_id")
        tarjeta = document.pop("tarjeta")
        torniquete = document.pop("torniquete")
        self.payload = {
            **document,
            "tarjeta_id": tarjeta["tarjeta_id"],
            "estacion_id": torniquete["estacion_id"],
            "torniquete_id": torniquete["torniquete_id"],
        }
        self.station = load_example("Estaciones")
        self.station["_id"] = self.payload["estacion_id"]
        self.other_station = deepcopy(self.station)
        self.other_station.update(_id=999, nombre="Otra estacion")
        self.other_station["torniquetes"][0]["marca"] = "Otra marca"
        self.stations = {
            self.station["_id"]: self.station,
            self.other_station["_id"]: self.other_station,
        }
        self.repo = MagicMock(spec=["collection", "create", "findById", "update", "findAll"])
        self.repo.collection = SimpleNamespace(name="usos_prueba")
        self.repo.create.side_effect = deepcopy
        self.repo.update.side_effect = lambda entity_id, document: deepcopy(document)
        self.counter = MagicMock(spec=["obtenerSiguienteId"])
        self.counter.obtenerSiguienteId.return_value = 123
        self.cards = MagicMock(spec=["findById"])
        card = load_example("Tarjetas")
        card["_id"] = self.payload["tarjeta_id"]
        self.cards.findById.side_effect = lambda entity_id: deepcopy(
            card if entity_id == card["_id"] else None
        )
        self.station_repo = MagicMock(spec=["findById", "findAll", "query"])
        self.station_repo.findById.side_effect = lambda entity_id: deepcopy(
            self.stations.get(entity_id)
        )
        self.station_repo.query.side_effect = AssertionError("No global torniquete lookup")
        self.station_repo.findAll.side_effect = AssertionError("No global station scan")
        self.service = UsoTarjetaService(
            self.repo, self.counter,
            tarjeta_repository=self.cards, estacion_repository=self.station_repo,
        )

    def test_station_id_is_required_in_input_and_full_update(self):
        for dto in (UsoTarjetaEntradaDTO, UsoTarjetaUpdateDTO):
            with self.subTest(dto=dto.__name__):
                self.assertEqual(dto(**self.payload).estacion_id, self.station["_id"])
                payload = {key: value for key, value in self.payload.items() if key != "estacion_id"}
                with self.assertRaises(ValidationError) as error:
                    dto(**payload)
                self.assertIn(("estacion_id",), [item["loc"] for item in error.exception.errors()])

    def test_same_local_id_in_two_stations_resolves_selected_station_and_summary(self):
        for station in self.stations.values():
            with self.subTest(station=station["_id"]):
                self.station_repo.reset_mock()
                dto = UsoTarjetaEntradaDTO(**{**self.payload, "estacion_id": station["_id"]})
                result = self.service.crear_uso_tarjeta(dto)
                self.cards.findById.assert_called_with(dto.tarjeta_id)
                self.station_repo.findById.assert_called_once_with(station["_id"])
                self.station_repo.query.assert_not_called()
                self.station_repo.findAll.assert_not_called()
                self.assertEqual(result.torniquete.torniquete_id, dto.torniquete_id)
                self.assertEqual(result.torniquete.estacion_id, station["_id"])
                self.assertEqual(result.torniquete.nombre_estacion, station["nombre"])
                saved = self.repo.create.call_args.args[0]
                self.assertNotIn("estacion_id", saved)
                self.assertEqual(saved["torniquete"], result.torniquete.model_dump())

    def test_missing_references_fail_before_id_allocation_or_write(self):
        for field, message in (
            ("tarjeta_id", "TarjetaEntity con id -1 no existe"),
            ("estacion_id", "EstacionEntity con id -1 no existe"),
            ("torniquete_id", "torniquete con id -1 en la estacion con id 26.*se encontraron 0"),
        ):
            with self.subTest(reference=field):
                dto = UsoTarjetaEntradaDTO(**{**self.payload, field: -1})
                with self.assertRaisesRegex(ValueError, message):
                    self.service.crear_uso_tarjeta(dto)
                self.counter.obtenerSiguienteId.assert_not_called()
                self.repo.create.assert_not_called()
                self.repo.update.assert_not_called()

    def test_match_in_other_station_does_not_resolve_missing_local_torniquete(self):
        self.station["torniquetes"] = []
        with self.assertRaisesRegex(ValueError, "estacion con id 26.*se encontraron 0"):
            self.service.crear_uso_tarjeta(UsoTarjetaEntradaDTO(**self.payload))
        self.counter.obtenerSiguienteId.assert_not_called()
        self.repo.create.assert_not_called()

    def test_duplicate_local_matches_fail_before_id_allocation_or_write(self):
        self.station["torniquetes"].append(deepcopy(self.station["torniquetes"][0]))
        with self.assertRaisesRegex(ValueError, "estacion con id 26.*se encontraron 2"):
            self.service.crear_uso_tarjeta(UsoTarjetaEntradaDTO(**self.payload))
        self.counter.obtenerSiguienteId.assert_not_called()
        self.repo.create.assert_not_called()

    def test_update_uses_selected_station_without_allocating_id(self):
        created = self.service.crear_uso_tarjeta(UsoTarjetaEntradaDTO(**self.payload))
        self.repo.findById.return_value = created.model_dump(by_alias=True)
        self.counter.reset_mock()
        dto = UsoTarjetaUpdateDTO(**{**self.payload, "estacion_id": self.other_station["_id"]})
        updated = self.service.actualizar_uso_tarjeta(123, dto)
        self.assertEqual(updated.torniquete.estacion_id, self.other_station["_id"])
        self.assertEqual(updated.torniquete.nombre_estacion, self.other_station["nombre"])
        self.assertEqual(self.repo.update.call_args.args[0], 123)
        self.counter.obtenerSiguienteId.assert_not_called()

    def test_estacion_rejects_duplicate_local_ids_on_create_and_update(self):
        self.station["torniquetes"].append(deepcopy(self.station["torniquetes"][0]))
        payload = {key: value for key, value in self.station.items() if key != "_id"}
        service = EstacionService(self.repo, self.counter)
        self.repo.findById.return_value = self.station
        with self.assertRaisesRegex(ValueError, "duplicados"):
            service.crear_estacion(EstacionEntradaDTO(**payload))
        with self.assertRaisesRegex(ValueError, "duplicados"):
            service.actualizar_estacion(self.station["_id"], EstacionUpdateDTO(**payload))
        self.counter.obtenerSiguienteId.assert_not_called()
        self.repo.create.assert_not_called()
        self.repo.update.assert_not_called()


class PaginationTest(unittest.TestCase):
    def test_all_domain_listings_forward_default_and_explicit_pagination(self):
        for folder, plural in (
            ("usuario", "usuarios"), ("vendedor", "vendedores"),
            ("conductor", "conductores"), ("mecanico", "mecanicos"),
            ("vehiculo", "vehiculos"), ("estacion", "estaciones"),
            ("ruta", "rutas"), ("tarjeta", "tarjetas"), ("recarga", "recargas"),
            ("uso_tarjeta", "usos_tarjeta"), ("turno", "turnos"),
            ("mantenimiento", "mantenimientos"),
        ):
            with self.subTest(service=folder):
                module = importlib.import_module(f"business.{folder}_service")
                service_type = getattr(module, "".join(part.title() for part in folder.split("_")) + "Service")
                # Avoid constructing real repositories, including related repositories.
                service = service_type.__new__(service_type)
                service.repository = MagicMock(spec=["findAll"])
                service.repository.findAll.return_value = []
                listing = getattr(service, f"listar_{plural}")
                self.assertEqual(listing(), [])
                service.repository.findAll.assert_called_once_with(limit=100, offset=0)
                service.repository.reset_mock()
                self.assertEqual(listing(7, 3), [])
                service.repository.findAll.assert_called_once_with(limit=7, offset=3)

    def test_user_query_forwards_pagination(self):
        from business.usuario_service import UsuarioService

        repo = MagicMock(spec=["query"])
        repo.query.return_value = []
        service = UsuarioService(repo, MagicMock())
        self.assertEqual(service.consultar_usuarios("{}"), [])
        repo.query.assert_called_once_with("{}", limit=100, offset=0)
        repo.reset_mock()
        self.assertEqual(service.consultar_usuarios("{}", 7, 3), [])
        repo.query.assert_called_once_with("{}", limit=7, offset=3)


if __name__ == "__main__":
    unittest.main()
