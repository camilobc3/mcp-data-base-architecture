import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock

from scripts.vectorial.reparar_metadatos_chunks import infer_chunk_metadata, repair_chunks


class ChunkMetadataInferenceTest(unittest.TestCase):
    def setUp(self):
        self.station_index = {"estacion central": {26}}
        self.vehicle_index = {"bus 204": {101}, "cabina 42": {303}}

    def test_extracts_unique_mentions_and_labeled_damage(self):
        chunk = {
            "contenido_chunk": (
                "Falla asociada: Deshilachado de cable.\n"
                "Revisar el BUS-204 en la Estación Central."
            ),
            "tipo_dano_relacionado": None,
            "vehiculo_id": None,
            "estacion_id": None,
        }

        updates, ambiguous = infer_chunk_metadata(
            chunk,
            station_index=self.station_index,
            vehicle_index=self.vehicle_index,
        )

        self.assertEqual(
            updates,
            {
                "tipo_dano_relacionado": "deshilachado_de_cable",
                "vehiculo_id": 101,
                "estacion_id": 26,
            },
        )
        self.assertEqual(ambiguous, set())

    def test_leaves_ambiguous_mentions_and_existing_values_untouched(self):
        chunk = {
            "contenido_chunk": (
                "Falla asociada: Corrosión.\n"
                "BUS-204 and CABINA-42, Estación Central."
            ),
            "tipo_dano_relacionado": "ya_asignado",
            "vehiculo_id": None,
            "estacion_id": 999,
        }
        vehicle_index = {"bus 204": {101}, "cabina 42": {303}}

        updates, ambiguous = infer_chunk_metadata(
            chunk,
            station_index=self.station_index,
            vehicle_index=vehicle_index,
        )

        self.assertEqual(updates, {})
        self.assertEqual(ambiguous, {"vehiculo_id"})

    def test_extracts_numeric_station_and_vehicle_ids_from_text(self):
        chunk = {
            "contenido_chunk": (
                "La estación (30) y el vehículo (314) se relacionan con el reporte."
            ),
            "tipo_dano_relacionado": None,
            "vehiculo_id": None,
            "estacion_id": None,
        }

        updates, ambiguous = infer_chunk_metadata(
            chunk,
            station_index={"estacion norte": {30}},
            vehicle_index={"bus 314": {314}},
        )

        self.assertEqual(updates, {"estacion_id": 30, "vehiculo_id": 314})
        self.assertEqual(ambiguous, set())

    def test_plural_id_lists_remain_ambiguous(self):
        chunk = {
            "contenido_chunk": "Las estaciones 30 y 31 se revisan en este procedimiento.",
            "tipo_dano_relacionado": None,
            "vehiculo_id": None,
            "estacion_id": None,
        }

        updates, ambiguous = infer_chunk_metadata(
            chunk,
            station_index={"estacion norte": {30}, "estacion sur": {31}},
            vehicle_index={},
        )

        self.assertEqual(updates, {})
        self.assertEqual(ambiguous, {"estacion_id"})

    def test_dry_run_does_not_write_and_apply_updates_only_null_fields(self):
        chunk = {
            "_id": 1,
            "chunk_id": "DOC-1-SENT-001",
            "contenido_chunk": "Falla asociada: Corrosión.\nEstación Central, BUS-204.",
            "tipo_dano_relacionado": None,
            "vehiculo_id": None,
            "estacion_id": None,
        }
        collection = MagicMock()
        collection.find.return_value.sort.return_value = [chunk]
        collection.update_one.return_value = SimpleNamespace(modified_count=1)

        dry_run = repair_chunks(
            collection,
            stations=[{"_id": 26, "nombre": "Estación Central"}],
            vehicles=[{"_id": 101, "placa_o_identificador": "BUS-204"}],
        )
        collection.update_one.assert_not_called()
        self.assertEqual(dry_run["mode"], "dry-run")
        self.assertEqual(dry_run["chunks_with_candidates"], 1)

        applied = repair_chunks(
            collection,
            stations=[{"_id": 26, "nombre": "Estación Central"}],
            vehicles=[{"_id": 101, "placa_o_identificador": "BUS-204"}],
            apply=True,
        )
        collection.update_one.assert_called_once_with(
            {
                "_id": 1,
                "tipo_dano_relacionado": None,
                "vehiculo_id": None,
                "estacion_id": None,
            },
            {
                "$set": {
                    "tipo_dano_relacionado": "corrosion",
                    "vehiculo_id": 101,
                    "estacion_id": 26,
                }
            },
        )
        self.assertEqual(applied["chunks_updated"], 1)


if __name__ == "__main__":
    unittest.main()
