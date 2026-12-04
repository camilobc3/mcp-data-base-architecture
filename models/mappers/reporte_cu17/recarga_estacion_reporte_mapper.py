from models.dto.reporte_cu17.recarga_estacion_dto import RecargaEstacionReporteDTO
from models.entity.reporte_cu17.recarga_estacion_reporte_entity import (
    RecargaEstacionReporteEntity,
)


class RecargaEstacionReporteMapper:
    @staticmethod
    def toResponseDTO(entity: RecargaEstacionReporteEntity) -> RecargaEstacionReporteDTO:
        return RecargaEstacionReporteDTO(
            periodo=entity.periodo,
            estacion_id=entity.estacion_id,
            nombre_estacion=entity.nombre_estacion,
            cantidad_recargas=entity.cantidad_recargas,
            monto_recargado_total=entity.monto_recargado_total,
        )

    @staticmethod
    def toResponseDTOList(
        entities: list[RecargaEstacionReporteEntity],
    ) -> list[RecargaEstacionReporteDTO]:
        return [RecargaEstacionReporteMapper.toResponseDTO(entity) for entity in entities]
