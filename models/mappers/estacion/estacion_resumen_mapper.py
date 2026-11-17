from models.dto.estacion.estacion_resumen_dto import EstacionResumenDTO
from models.entity.estacion_entity import EstacionEntity
from models.entity.resumenes.estacion_resumen import EstacionResumen


class EstacionResumenMapper:
    @staticmethod
    def toResumen(estacion: EstacionEntity) -> EstacionResumen:
        return EstacionResumen(
            estacion_id=estacion._id,
            nombre=estacion.nombre,
        )

    @staticmethod
    def toResponseDTO(resumen: EstacionResumen) -> EstacionResumenDTO:
        return EstacionResumenDTO(
            estacion_id=resumen.estacion_id,
            nombre=resumen.nombre,
        )

    @staticmethod
    def toResponseDTOList(resumenes: list[EstacionResumen]) -> list[EstacionResumenDTO]:
        return [EstacionResumenMapper.toResponseDTO(resumen) for resumen in resumenes]
