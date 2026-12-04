from dataclasses import dataclass
from datetime import datetime
from typing import Any

from models.entity.embebidos.consulta_caso_prueba import ConsultaCasoPrueba
from models.entity.embebidos.consulta_ejecucion import ConsultaEjecucion
from models.entity.embebidos.consulta_filtros import ConsultaFiltros


@dataclass
class ConsultaEntity:
    _id: int
    tipo_consulta: str
    texto_pregunta: str | None
    imagen_origen: str | None
    fecha: datetime
    filtros: ConsultaFiltros
    caso_prueba: ConsultaCasoPrueba | None
    ejecuciones: list[ConsultaEjecucion]
    origen: str = "MCP"
    herramienta: str | None = None
    parametros: dict[str, Any] | None = None
    consulta_generada: str | None = None
    total_resultados: int | None = None
    duracion_ms: int | None = None
    estado: str = "COMPLETADA"
