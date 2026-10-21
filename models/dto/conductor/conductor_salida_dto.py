from pydantic import Field

from models.dto.conductor.conductor_entrada_dto import ConductorEntradaDTO


class ConductorSalidaDTO(ConductorEntradaDTO):
    id: int = Field(alias="_id")
