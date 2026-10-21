from datetime import datetime

from models.dto.common_dto import DTOBase
from models.dto.evaluacion_metricas.evaluacion_metricas_entrada_dto import EvaluacionMetricasEntradaDTO


class EvaluacionEntradaDTO(DTOBase):
    consulta_id: int
    estrategia_chunking: str
    metricas: EvaluacionMetricasEntradaDTO
    avg_text_score: float
    avg_image_score: float
    score_global: float
    modelo_eval: str
    fecha: datetime
