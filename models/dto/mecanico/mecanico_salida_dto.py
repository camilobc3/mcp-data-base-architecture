from pydantic import Field

from models.dto.mecanico.mecanico_entrada_dto import MecanicoEntradaDTO


class MecanicoSalidaDTO(MecanicoEntradaDTO):
    id: int = Field(alias="_id")
