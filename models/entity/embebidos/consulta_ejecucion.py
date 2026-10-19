from dataclasses import dataclass

from models.entity.embebidos.consulta_resultado_imagen import ConsultaResultadoImagen
from models.entity.embebidos.consulta_resultado_texto import ConsultaResultadoTexto


@dataclass
class ConsultaEjecucion:
    estrategia_chunking: str
    top_k_text: int
    top_k_images: int
    respuesta_generada: str
    resultados: list[ConsultaResultadoTexto | ConsultaResultadoImagen]
