from dataclasses import dataclass, field
from datetime import datetime

from models.entity.embebidos.evaluacion_metricas import EvaluacionMetricas
from models.entity.embebidos.consulta_resultado_imagen import ConsultaResultadoImagen
from models.entity.embebidos.consulta_resultado_texto import ConsultaResultadoTexto


@dataclass
class EvaluacionEntity:
    _id: int
    consulta_id: int
    estrategia_chunking: str | None
    fecha: datetime
    tipo_busqueda: str = "VECTORIAL"
    run_id: str | None = None
    resultados: list[ConsultaResultadoTexto | ConsultaResultadoImagen] = field(default_factory=list)
    respuesta_generada: str | None = None
    evidencia_suficiente: bool | None = None
    modelo_respuesta: str | None = None
    metricas: EvaluacionMetricas | None = None
    avg_text_score: float | None = None
    avg_image_score: float | None = None
    score_global: float | None = None
    modelo_eval: str | None = None
