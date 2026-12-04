import unittest
from datetime import date, datetime, timezone
from unittest.mock import MagicMock

from business.reporte_cu17_service import ReporteCU17Service
from data.reporte_cu17_repository import (
    ReporteCU17Repository,
    build_cu17_refresh_pipeline,
    build_cu17_report_pipeline,
)
from models.entity.reporte_cu17.recarga_estacion_reporte_entity import (
    RecargaEstacionReporteEntity,
)
from models.entity.reporte_cu17.turno_ruta_vehiculo_reporte_entity import (
    TurnoRutaVehiculoReporteEntity,
)
from models.entity.reporte_cu17.uso_estacion_reporte_entity import (
    UsoEstacionReporteEntity,
)


class CU17PipelineTest(unittest.TestCase):
    def test_refresh_materializes_separate_sections_with_lookups_and_atomic_output(self):
        pipeline = build_cu17_refresh_pipeline(
            summary_collection="resumen_cu17",
            recharge_collection="recargas",
            shift_collection="turnos",
            station_collection="estaciones",
            route_collection="rutas",
            vehicle_collection="vehiculos",
        )

        self.assertIn("$match", pipeline[0])
        self.assertIn("$lookup", pipeline[1])
        self.assertTrue(any("$group" in stage for stage in pipeline))
        self.assertTrue(any("$project" in stage for stage in pipeline))
        union_stages = [stage["$unionWith"] for stage in pipeline if "$unionWith" in stage]
        self.assertEqual([stage["coll"] for stage in union_stages], ["recargas", "turnos"])
        self.assertEqual(pipeline[-1], {"$out": "resumen_cu17"})

        usage_group = next(stage["$group"] for stage in pipeline if "$group" in stage)
        self.assertEqual(usage_group["cantidad_usos"], {"$sum": 1})
        self.assertEqual(
            usage_group["monto_descontado_total"],
            {"$sum": "$monto_descontado"},
        )
        self.assertEqual(
            union_stages[0]["pipeline"][-2]["$group"]["monto_recargado_total"],
            {"$sum": "$monto"},
        )
        self.assertEqual(
            union_stages[1]["pipeline"][-2]["$group"]["cantidad_turnos"],
            {"$sum": 1},
        )

    def test_report_groups_by_day_or_month_and_limits_each_section(self):
        start = date(2026, 1, 1)
        end = date(2026, 1, 31)

        daily = build_cu17_report_pipeline(
            start_date=start,
            end_date=end,
            granularity="diario",
            limit=50,
        )

        self.assertEqual(
            daily[0]["$match"],
            {
                "seccion": {
                    "$in": [
                        "usos_por_estacion",
                        "recargas_por_estacion",
                        "turnos_por_ruta_vehiculo",
                    ]
                },
                "fecha": {"$gte": "2026-01-01", "$lte": "2026-01-31"},
            },
        )
        self.assertEqual(
            set(daily[1]["$facet"]),
            {
                "usos_por_estacion",
                "recargas_por_estacion",
                "turnos_por_ruta_vehiculo",
            },
        )
        monthly = build_cu17_report_pipeline(
            start_date=start,
            end_date=end,
            granularity="mensual",
            limit=50,
        )
        daily_group = daily[1]["$facet"]["usos_por_estacion"][1]["$group"]
        monthly_turn_groups = monthly[1]["$facet"]["turnos_por_ruta_vehiculo"]
        monthly_group = monthly_turn_groups[1]["$group"]
        self.assertEqual(daily_group["_id"]["periodo"], "$fecha")
        self.assertEqual(
            monthly_group["_id"]["periodo"],
            {"$substrBytes": ["$fecha", 0, 7]},
        )
        self.assertIn("ruta_id", monthly_group["_id"])
        self.assertIn("vehiculo_id", monthly_group["_id"])
        self.assertEqual(monthly_turn_groups[-1], {"$limit": 50})

    def test_refresh_uses_shared_mongo_collection_and_records_completion(self):
        client = MagicMock()
        database = MagicMock()
        summary_collection = MagicMock()
        usage_collection = MagicMock()
        cursor = MagicMock()
        cursor.__enter__.return_value = cursor
        cursor.__iter__.return_value = iter([])
        usage_collection.aggregate.return_value = cursor
        summary_collection.name = "resumen_cu17"
        summary_collection.database = database
        summary_collection.with_options.return_value = summary_collection
        summary_collection.count_documents.return_value = 4
        client.__getitem__.return_value = database

        def collection_for(name):
            return summary_collection if name == "resumen_cu17" else usage_collection

        database.__getitem__.side_effect = collection_for
        repository = ReporteCU17Repository(client=client)

        self.assertEqual(repository.refrescar_resumen(), 4)
        pipeline = usage_collection.aggregate.call_args.args[0]
        self.assertEqual(pipeline[-1], {"$out": "resumen_cu17"})
        summary_collection.create_index.assert_called_once_with(
            [("seccion", 1), ("fecha", 1)],
            name="cu17_seccion_fecha",
        )
        self.assertEqual(summary_collection.replace_one.call_args.kwargs["upsert"], True)

    def test_repository_maps_aggregated_documents_to_read_entities(self):
        repository = object.__new__(ReporteCU17Repository)
        repository.collection = MagicMock()
        repository.collection.aggregate.return_value = [{
            "usos_por_estacion": [{
                "periodo": "2026-01",
                "estacion_id": 8,
                "nombre_estacion": "Centro",
                "cantidad_usos": 3,
                "monto_descontado_total": 1500.0,
            }],
            "recargas_por_estacion": [{
                "periodo": "2026-01",
                "estacion_id": 8,
                "nombre_estacion": "Centro",
                "cantidad_recargas": 2,
                "monto_recargado_total": 3000.0,
            }],
            "turnos_por_ruta_vehiculo": [{
                "periodo": "2026-01",
                "ruta_id": 2,
                "nombre_ruta": "Ruta A",
                "vehiculo_id": 5,
                "placa_o_identificador": "BUS-5",
                "tipo_vehiculo": "BUS",
                "cantidad_turnos": 4,
            }],
        }]

        usos, recargas, turnos = repository.leer_reporte(
            date(2026, 1, 1), date(2026, 1, 31), "mensual", 100
        )

        self.assertEqual(usos, [UsoEstacionReporteEntity("2026-01", 8, "Centro", 3, 1500.0)])
        self.assertEqual(
            recargas,
            [RecargaEstacionReporteEntity("2026-01", 8, "Centro", 2, 3000.0)],
        )
        self.assertEqual(
            turnos,
            [TurnoRutaVehiculoReporteEntity("2026-01", 2, "Ruta A", 5, "BUS-5", "BUS", 4)],
        )
        self.assertEqual(repository.collection.aggregate.call_count, 1)


class CU17ReportServiceTest(unittest.TestCase):
    def setUp(self):
        self.repository = MagicMock()
        self.repository.obtener_actualizacion.return_value = datetime(
            2026, 12, 2, 20, 0, tzinfo=timezone.utc
        )
        self.repository.leer_reporte.return_value = (
            [UsoEstacionReporteEntity("2026-01", 8, "Centro", 3, 1500.0)],
            [RecargaEstacionReporteEntity("2026-01", 8, "Centro", 2, 3000.0)],
            [TurnoRutaVehiculoReporteEntity(
                "2026-01", 2, "Ruta A", 5, "BUS-5", "BUS", 4
            )],
        )
        self.service = ReporteCU17Service(repository=self.repository)

    def test_generates_daily_or_monthly_report_from_separate_summary_sections(self):
        result = self.service.generar_reporte(
            date(2026, 1, 1), date(2026, 1, 31), granularidad="mensual"
        )

        self.assertEqual(result.granularidad, "mensual")
        self.assertEqual(result.actualizado_en.year, 2026)
        self.assertEqual(result.usos_por_estacion[0].cantidad_usos, 3)
        self.assertEqual(result.recargas_por_estacion[0].monto_recargado_total, 3000.0)
        self.assertEqual(result.turnos_por_ruta_vehiculo[0].ruta_id, 2)
        self.repository.leer_reporte.assert_called_once_with(
            date(2026, 1, 1),
            date(2026, 1, 31),
            "mensual",
            100,
        )

    def test_rejects_reversed_period_and_missing_materialized_summary(self):
        with self.assertRaisesRegex(ValueError, "posterior"):
            self.service.generar_reporte(date(2026, 2, 1), date(2026, 1, 1))

        self.repository.obtener_actualizacion.return_value = None
        with self.assertRaisesRegex(ValueError, "resumen CU-17 aún no está generado"):
            self.service.generar_reporte(date(2026, 1, 1), date(2026, 1, 31))

    def test_rejects_unsupported_granularity_before_repository_access(self):
        with self.assertRaisesRegex(ValueError, "granularidad"):
            self.service.generar_reporte(
                date(2026, 1, 1),
                date(2026, 1, 31),
                granularidad="semanal",
            )
        self.repository.obtener_actualizacion.assert_not_called()
