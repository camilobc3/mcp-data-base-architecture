from datetime import datetime
from typing import Annotated

from pydantic import Field
from models.dto.common_dto import DTOBase
from models.dto.evaluacion_metricas.evaluacion_metricas_entrada_dto import EvaluacionMetricasEntradaDTO
from models.dto.consulta_resultado_imagen.consulta_resultado_imagen_entrada_dto import (
    ConsultaResultadoImagenEntradaDTO,
)
from models.dto.consulta_resultado_texto.consulta_resultado_texto_entrada_dto import (
    ConsultaResultadoTextoEntradaDTO,
)


class EvaluacionEntradaDTO(DTOBase):
    consulta_id: int
    estrategia_chunking: str | None = None
    tipo_busqueda: str = "VECTORIAL"
    run_id: str | None = None
    resultados: list[Annotated[
        ConsultaResultadoTextoEntradaDTO | ConsultaResultadoImagenEntradaDTO,
        Field(discriminator="tipo_resultado"),
    ]] = Field(default_factory=list)
    respuesta_generada: str | None = None
    evidencia_suficiente: bool | None = None
    modelo_respuesta: str | None = None
    metricas: EvaluacionMetricasEntradaDTO | None = None
    avg_text_score: float | None = None
    avg_image_score: float | None = None
    score_global: float | None = None
    modelo_eval: str | None = None
    fecha: datetime
