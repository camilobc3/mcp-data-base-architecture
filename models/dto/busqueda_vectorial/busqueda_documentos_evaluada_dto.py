from typing import Literal

from models.dto.common_dto import DTOBase
from models.dto.tipos_dto import BsonInt
from models.dto.busqueda_vectorial.documento_resultado_dto import (
    DocumentoResultadoBusquedaDTO,
)


class BusquedaDocumentosEvaluadaDTO(DTOBase):
    tipo_busqueda: Literal["VECTORIAL"]
    run_id: str
    consulta_id: BsonInt
    evaluacion_id: BsonInt
    resultados: list[DocumentoResultadoBusquedaDTO]
