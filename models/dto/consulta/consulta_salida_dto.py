from datetime import datetime
from typing import Any

from pydantic import Field

from models.dto.common_dto import DTOBase
from models.dto.consulta_caso_prueba.consulta_caso_prueba_salida_dto import ConsultaCasoPruebaSalidaDTO
from models.dto.consulta_ejecucion.consulta_ejecucion_salida_dto import ConsultaEjecucionSalidaDTO
from models.dto.consulta_filtros.consulta_filtros_salida_dto import ConsultaFiltrosSalidaDTO


class ConsultaSalidaDTO(DTOBase):
    id: int = Field(alias="_id")
    tipo_consulta: str
    texto_pregunta: str | None
    imagen_origen: str | None
    fecha: datetime
    filtros: ConsultaFiltrosSalidaDTO
    caso_prueba: ConsultaCasoPruebaSalidaDTO | None
    ejecuciones: list[ConsultaEjecucionSalidaDTO]
    origen: str = "MCP"
    herramienta: str | None = None
    parametros: dict[str, Any] | None = None
    consulta_generada: str | None = None
    total_resultados: int | None = None
    duracion_ms: int | None = None
    estado: str = "COMPLETADA"
