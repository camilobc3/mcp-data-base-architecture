from pydantic import Field

from models.dto.common_dto import DTOBase


class ConsultaDinamicaEntradaDTO(DTOBase):
    consulta: str = Field(min_length=1, pattern=r"\S")
