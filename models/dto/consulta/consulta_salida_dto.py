from datetime import datetime

from pydantic import Field

from models.dto.common_dto import DTOBase
from models.dto.consulta_caso_prueba.consulta_caso_prueba_salida_dto import ConsultaCasoPruebaSalidaDTO
from models.dto.consulta_ejecucion.consulta_ejecucion_salida_dto import ConsultaEjecucionSalidaDTO
from models.dto.consulta_filtros.consulta_filtros_salida_dto import ConsultaFiltrosSalidaDTO


class ConsultaSalidaDTO(DTOBase):
    id: int = Field(alias="_id")
    tipo_consulta: str
    texto_pregunta: str
    imagen_origen: str | None
    fecha: datetime
    filtros: ConsultaFiltrosSalidaDTO
    caso_prueba: ConsultaCasoPruebaSalidaDTO
    ejecuciones: list[ConsultaEjecucionSalidaDTO]
