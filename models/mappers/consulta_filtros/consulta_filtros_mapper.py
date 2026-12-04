from models.dto.consulta_filtros.consulta_filtros_entrada_dto import ConsultaFiltrosEntradaDTO
from models.dto.consulta_filtros.consulta_filtros_salida_dto import ConsultaFiltrosSalidaDTO
from models.entity.embebidos.consulta_filtros import ConsultaFiltros


class ConsultaFiltrosMapper:
    @staticmethod
    def toEntity(dto: ConsultaFiltrosEntradaDTO) -> ConsultaFiltros:
        return ConsultaFiltros(
            tipo_vehiculo=dto.tipo_vehiculo,
            modalidad=dto.modalidad,
            tipo_documento=dto.tipo_documento,
        )

    @staticmethod
    def toResponseDTO(entity: ConsultaFiltros) -> ConsultaFiltrosSalidaDTO:
        return ConsultaFiltrosSalidaDTO(
            tipo_vehiculo=entity.tipo_vehiculo,
            modalidad=entity.modalidad,
            tipo_documento=entity.tipo_documento,
        )

    @staticmethod
    def toResponseDTOList(entities: list[ConsultaFiltros]) -> list[ConsultaFiltrosSalidaDTO]:
        return [ConsultaFiltrosMapper.toResponseDTO(entity) for entity in entities]
