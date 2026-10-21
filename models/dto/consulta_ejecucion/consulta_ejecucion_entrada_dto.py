from typing import Annotated

from pydantic import Field

from models.dto.common_dto import DTOBase
from models.dto.consulta_resultado_imagen.consulta_resultado_imagen_entrada_dto import ConsultaResultadoImagenEntradaDTO
from models.dto.consulta_resultado_texto.consulta_resultado_texto_entrada_dto import ConsultaResultadoTextoEntradaDTO


class ConsultaEjecucionEntradaDTO(DTOBase):
    estrategia_chunking: str
    top_k_text: int
    top_k_images: int
    respuesta_generada: str
    resultados: list[Annotated[
        ConsultaResultadoTextoEntradaDTO | ConsultaResultadoImagenEntradaDTO,
        Field(discriminator="tipo_resultado"),
    ]]
