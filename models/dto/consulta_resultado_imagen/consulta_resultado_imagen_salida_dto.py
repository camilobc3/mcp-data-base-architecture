from typing import Literal

from models.dto.common_dto import DTOBase
from models.dto.consulta_imagen_ref.consulta_imagen_ref_salida_dto import ConsultaImagenRefSalidaDTO


class ConsultaResultadoImagenSalidaDTO(DTOBase):
    tipo_resultado: Literal["IMAGEN"]
    ranking: int
    score_similitud: float
    imagen_ref: ConsultaImagenRefSalidaDTO
    descripcion: str
