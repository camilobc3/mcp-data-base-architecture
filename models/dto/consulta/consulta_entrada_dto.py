from datetime import datetime

from models.dto.common_dto import DTOBase
from models.dto.consulta_caso_prueba.consulta_caso_prueba_entrada_dto import ConsultaCasoPruebaEntradaDTO
from models.dto.consulta_ejecucion.consulta_ejecucion_entrada_dto import ConsultaEjecucionEntradaDTO
from models.dto.consulta_filtros.consulta_filtros_entrada_dto import ConsultaFiltrosEntradaDTO


class ConsultaEntradaDTO(DTOBase):
    tipo_consulta: str
    texto_pregunta: str
    imagen_origen: str | None
    fecha: datetime
    filtros: ConsultaFiltrosEntradaDTO
    caso_prueba: ConsultaCasoPruebaEntradaDTO
    ejecuciones: list[ConsultaEjecucionEntradaDTO]
