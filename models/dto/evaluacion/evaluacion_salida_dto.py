from datetime import datetime

from pydantic import Field

from models.dto.common_dto import DTOBase
from models.dto.evaluacion_metricas.evaluacion_metricas_salida_dto import EvaluacionMetricasSalidaDTO


class EvaluacionSalidaDTO(DTOBase):
    id: int = Field(alias="_id")
    consulta_id: int
    estrategia_chunking: str
    metricas: EvaluacionMetricasSalidaDTO
    avg_text_score: float
    avg_image_score: float
    score_global: float
    modelo_eval: str
    fecha: datetime
