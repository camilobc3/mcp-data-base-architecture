from models.dto.common_dto import DTOBase


class EvaluacionMetricasEntradaDTO(DTOBase):
    faithfulness: float
    answer_relevancy: float
    context_recall: float
