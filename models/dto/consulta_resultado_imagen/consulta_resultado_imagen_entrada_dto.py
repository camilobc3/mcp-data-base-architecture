from typing import Literal

from models.dto.common_dto import DTOBase
from models.dto.consulta_imagen_ref.consulta_imagen_ref_entrada_dto import ConsultaImagenRefEntradaDTO


class ConsultaResultadoImagenEntradaDTO(DTOBase):
    tipo_resultado: Literal["IMAGEN"]
    ranking: int
    score_similitud: float
    imagen_ref: ConsultaImagenRefEntradaDTO
    descripcion: str
