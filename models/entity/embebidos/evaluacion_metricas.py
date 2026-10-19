from dataclasses import dataclass


@dataclass
class EvaluacionMetricas:
    faithfulness: float
    answer_relevancy: float
    context_recall: float
