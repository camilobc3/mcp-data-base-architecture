from pydantic import Field

from models.dto.common_dto import DTOBase


class ConsultaCasoPruebaEntradaDTO(DTOBase):
    codigo: str
    ground_truth: str | None = None
    caso_uso: str | None = None
    involucra: list[str] = Field(default_factory=list)
    criterio_evaluacion: str | None = None
    comportamiento_esperado: str | None = None
