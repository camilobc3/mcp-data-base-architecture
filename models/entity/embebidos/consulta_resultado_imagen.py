from dataclasses import dataclass
from typing import Literal

from models.entity.embebidos.consulta_imagen_ref import ConsultaImagenRef


@dataclass
class ConsultaResultadoImagen:
    tipo_resultado: Literal["IMAGEN"]
    ranking: int
    score_similitud: float
    imagen_ref: ConsultaImagenRef
    descripcion: str
