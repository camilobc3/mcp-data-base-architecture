from dataclasses import dataclass
from datetime import datetime

from models.entity.embebidos.consulta_caso_prueba import ConsultaCasoPrueba
from models.entity.embebidos.consulta_ejecucion import ConsultaEjecucion
from models.entity.embebidos.consulta_filtros import ConsultaFiltros


@dataclass
class ConsultaEntity:
    _id: int
    tipo_consulta: str
    texto_pregunta: str
    imagen_origen: str | None
    fecha: datetime
    filtros: ConsultaFiltros
    caso_prueba: ConsultaCasoPrueba
    ejecuciones: list[ConsultaEjecucion]
