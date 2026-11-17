from models.dto.torniquete.torniquete_resumen_dto import TorniqueteResumenDTO
from models.entity.embebidos.torniquete_entity import TorniqueteEntity
from models.entity.estacion_entity import EstacionEntity
from models.entity.resumenes.torniquete_resumen import TorniqueteResumen


class TorniqueteResumenMapper:
    @staticmethod
    def toResumen(
        torniquete: TorniqueteEntity, *, estacion: EstacionEntity,
    ) -> TorniqueteResumen:
        return TorniqueteResumen(
            torniquete_id=torniquete.torniquete_id,
            estacion_id=estacion._id,
            nombre_estacion=estacion.nombre,
        )

    @staticmethod
    def toResponseDTO(resumen: TorniqueteResumen) -> TorniqueteResumenDTO:
        return TorniqueteResumenDTO(
            torniquete_id=resumen.torniquete_id,
            estacion_id=resumen.estacion_id,
            nombre_estacion=resumen.nombre_estacion,
        )

    @staticmethod
    def toResponseDTOList(
        resumenes: list[TorniqueteResumen],
    ) -> list[TorniqueteResumenDTO]:
        return [TorniqueteResumenMapper.toResponseDTO(resumen) for resumen in resumenes]
