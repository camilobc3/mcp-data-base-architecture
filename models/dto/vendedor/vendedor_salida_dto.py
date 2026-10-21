from pydantic import Field

from models.dto.vendedor.vendedor_entrada_dto import VendedorEntradaDTO


class VendedorSalidaDTO(VendedorEntradaDTO):
    id: int = Field(alias="_id")
