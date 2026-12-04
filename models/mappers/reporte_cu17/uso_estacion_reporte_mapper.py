from models.dto.reporte_cu17.uso_estacion_dto import UsoEstacionReporteDTO
from models.entity.reporte_cu17.uso_estacion_reporte_entity import (
    UsoEstacionReporteEntity,
)


class UsoEstacionReporteMapper:
    @staticmethod
    def toResponseDTO(entity: UsoEstacionReporteEntity) -> UsoEstacionReporteDTO:
        return UsoEstacionReporteDTO(
            periodo=entity.periodo,
            estacion_id=entity.estacion_id,
            nombre_estacion=entity.nombre_estacion,
            cantidad_usos=entity.cantidad_usos,
            monto_descontado_total=entity.monto_descontado_total,
        )

    @staticmethod
    def toResponseDTOList(
        entities: list[UsoEstacionReporteEntity],
    ) -> list[UsoEstacionReporteDTO]:
        return [UsoEstacionReporteMapper.toResponseDTO(entity) for entity in entities]
