from dataclasses import dataclass, field


@dataclass
class ConsultaCasoPrueba:
    codigo: str
    ground_truth: str | None = None
    caso_uso: str | None = None
    involucra: list[str] = field(default_factory=list)
    criterio_evaluacion: str | None = None
    comportamiento_esperado: str | None = None
