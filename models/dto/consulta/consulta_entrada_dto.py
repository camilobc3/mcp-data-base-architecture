from datetime import datetime
from typing import Any

from pydantic import Field

from models.dto.common_dto import DTOBase
from models.dto.consulta_caso_prueba.consulta_caso_prueba_entrada_dto import ConsultaCasoPruebaEntradaDTO
from models.dto.consulta_ejecucion.consulta_ejecucion_entrada_dto import ConsultaEjecucionEntradaDTO
from models.dto.consulta_filtros.consulta_filtros_entrada_dto import ConsultaFiltrosEntradaDTO


class ConsultaEntradaDTO(DTOBase):
    tipo_consulta: str
    texto_pregunta: str | None = None
    imagen_origen: str | None = None
    fecha: datetime
    filtros: ConsultaFiltrosEntradaDTO = Field(default_factory=ConsultaFiltrosEntradaDTO)
    caso_prueba: ConsultaCasoPruebaEntradaDTO | None = None
    ejecuciones: list[ConsultaEjecucionEntradaDTO] = Field(default_factory=list)
    origen: str = "MCP"
    herramienta: str | None = None
    parametros: dict[str, Any] | None = None
    consulta_generada: str | None = None
    total_resultados: int | None = None
    duracion_ms: int | None = None
    estado: str = "COMPLETADA"
