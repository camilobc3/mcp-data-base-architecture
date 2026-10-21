from typing import Annotated

from pydantic import Field

from models.dto.common_dto import DTOBase
from models.dto.consulta_resultado_imagen.consulta_resultado_imagen_salida_dto import ConsultaResultadoImagenSalidaDTO
from models.dto.consulta_resultado_texto.consulta_resultado_texto_salida_dto import ConsultaResultadoTextoSalidaDTO


class ConsultaEjecucionSalidaDTO(DTOBase):
    estrategia_chunking: str
    top_k_text: int
    top_k_images: int
    respuesta_generada: str
    resultados: list[Annotated[
        ConsultaResultadoTextoSalidaDTO | ConsultaResultadoImagenSalidaDTO,
        Field(discriminator="tipo_resultado"),
    ]]
