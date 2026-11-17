from models.dto.evaluacion_metricas.evaluacion_metricas_entrada_dto import (
    EvaluacionMetricasEntradaDTO,
)
from models.dto.evaluacion_metricas.evaluacion_metricas_salida_dto import (
    EvaluacionMetricasSalidaDTO,
)
from models.entity.embebidos.evaluacion_metricas import EvaluacionMetricas


class EvaluacionMetricasMapper:
    @staticmethod
    def toEntity(dto: EvaluacionMetricasEntradaDTO) -> EvaluacionMetricas:
        return EvaluacionMetricas(
            faithfulness=dto.faithfulness,
            answer_relevancy=dto.answer_relevancy,
            context_recall=dto.context_recall,
        )

    @staticmethod
    def toResponseDTO(entity: EvaluacionMetricas) -> EvaluacionMetricasSalidaDTO:
        return EvaluacionMetricasSalidaDTO(
            faithfulness=entity.faithfulness,
            answer_relevancy=entity.answer_relevancy,
            context_recall=entity.context_recall,
        )

    @staticmethod
    def toResponseDTOList(
        entities: list[EvaluacionMetricas],
    ) -> list[EvaluacionMetricasSalidaDTO]:
        return [EvaluacionMetricasMapper.toResponseDTO(entity) for entity in entities]
