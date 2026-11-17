from models.dto.trayectos.trayectos_resumen_dto import TrayectosResumenDTO
from models.entity.resumenes.trayectos_resumen import TrayectosResumen


class TrayectosResumenMapper:
    @staticmethod
    def toResponseDTO(resumen: TrayectosResumen) -> TrayectosResumenDTO:
        return TrayectosResumenDTO(
            orden=resumen.orden,
            estacion_id=resumen.estacion_id,
            nombre_estacion=resumen.nombre_estacion,
            distancia_cumulada=resumen.distancia_cumulada,
            es_terminal=resumen.es_terminal,
        )

    @staticmethod
    def toResponseDTOList(
        resumenes: list[TrayectosResumen],
    ) -> list[TrayectosResumenDTO]:
        return [TrayectosResumenMapper.toResponseDTO(resumen) for resumen in resumenes]
