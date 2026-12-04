from models.dto.reporte_cu17.turno_ruta_vehiculo_dto import TurnoRutaVehiculoReporteDTO
from models.entity.reporte_cu17.turno_ruta_vehiculo_reporte_entity import (
    TurnoRutaVehiculoReporteEntity,
)


class TurnoRutaVehiculoReporteMapper:
    @staticmethod
    def toResponseDTO(
        entity: TurnoRutaVehiculoReporteEntity,
    ) -> TurnoRutaVehiculoReporteDTO:
        return TurnoRutaVehiculoReporteDTO(
            periodo=entity.periodo,
            ruta_id=entity.ruta_id,
            nombre_ruta=entity.nombre_ruta,
            vehiculo_id=entity.vehiculo_id,
            placa_o_identificador=entity.placa_o_identificador,
            tipo_vehiculo=entity.tipo_vehiculo,
            cantidad_turnos=entity.cantidad_turnos,
        )

    @staticmethod
    def toResponseDTOList(
        entities: list[TurnoRutaVehiculoReporteEntity],
    ) -> list[TurnoRutaVehiculoReporteDTO]:
        return [TurnoRutaVehiculoReporteMapper.toResponseDTO(entity) for entity in entities]
