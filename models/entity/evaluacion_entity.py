from dataclasses import dataclass
from datetime import datetime

from models.entity.embebidos.evaluacion_metricas import EvaluacionMetricas


@dataclass
class EvaluacionEntity:
    _id: int
    consulta_id: int
    estrategia_chunking: str
    metricas: EvaluacionMetricas
    avg_text_score: float
    avg_image_score: float
    score_global: float
    modelo_eval: str
    fecha: datetime
