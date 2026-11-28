import unittest
from datetime import datetime, timedelta, timezone

from bson.int64 import Int64
from pydantic import ValidationError

from models.dto.consulta.consulta_entrada_dto import ConsultaEntradaDTO
from models.dto.documento_chunk.documento_chunk_entrada_dto import DocumentoChunkEntradaDTO
from models.dto.repuesto.repuesto_entrada_dto import RepuestoEntradaDTO
from models.dto.usuario.usuario_entrada_dto import UsuarioEntradaDTO
from test_dto_contracts import load_example


class DTOValidationTest(unittest.TestCase):
    def repuesto(self, **changes):
        return RepuestoEntradaDTO.model_validate({
            "repuesto_id": 1, "nombre": "Filtro", "cantidad": 2,
            "costo_unitario": 10.5, **changes,
        })

    def test_integer_fields_reject_boolean_string_and_out_of_bson_values(self):
        for field in ("repuesto_id", "cantidad"):
            for value in (True, False, "1", 1.0, -(2**63) - 1, 2**63):
                with self.subTest(field=field, value=value), self.assertRaises(ValidationError):
                    self.repuesto(**{field: value})

    def test_integer_fields_accept_native_and_bson_signed_boundaries(self):
        for value in (-(2**63), 0, 2**63 - 1, Int64(42)):
            with self.subTest(value=value):
                self.assertEqual(self.repuesto(repuesto_id=value).repuesto_id, value)

    def test_float_fields_reject_nonfinite_values_and_booleans(self):
        for value in (True, False, float("nan"), float("inf"), float("-inf")):
            with self.subTest(value=value), self.assertRaises(ValidationError):
                self.repuesto(costo_unitario=value)

    def test_embedding_elements_reject_booleans_and_nonfinite_values(self):
        document = load_example("Chunks_Documentos")[0]
        document.pop("_id")
        for value in (True, float("nan"), float("inf")):
            with self.subTest(value=value), self.assertRaises(ValidationError):
                DocumentoChunkEntradaDTO.model_validate({**document, "embedding": [0.1, value]})

    def test_dates_are_normalized_to_utc_without_changing_the_instant(self):
        document = load_example("Usuarios")
        document.pop("_id")
        instant = datetime(2026, 11, 16, 9, 0, tzinfo=timezone(timedelta(hours=-5)))
        result = UsuarioEntradaDTO.model_validate({**document, "fecha_registro": instant.isoformat()})
        self.assertIs(result.fecha_registro.tzinfo, timezone.utc)
        self.assertEqual(result.fecha_registro, instant)
        self.assertEqual(result.fecha_registro.hour, 14)

    def test_naive_dates_keep_the_existing_utc_interpretation(self):
        document = load_example("Usuarios")
        document.pop("_id")
        naive = datetime(2026, 11, 16, 14, 0)
        result = UsuarioEntradaDTO.model_validate({**document, "fecha_registro": naive})
        self.assertEqual(result.fecha_registro, naive.replace(tzinfo=timezone.utc))

    def test_numeric_validation_does_not_break_discriminated_results(self):
        self.assertIn("properties", ConsultaEntradaDTO.model_json_schema())
        document = load_example("Consultas")
        document.pop("_id")
        for execution in document["ejecuciones"]:
            for result in execution["resultados"]:
                if result["tipo_resultado"] == "TEXTO":
                    result["chunk_ref"] = {"documento_id": result["chunk_ref"]["documento_id"]}
                else:
                    result["imagen_ref"] = {"imagen_id": result["imagen_ref"]["imagen_id"]}
        request = ConsultaEntradaDTO.model_validate(document)
        self.assertEqual(len(request.ejecuciones), len(document["ejecuciones"]))


if __name__ == "__main__":
    unittest.main()
