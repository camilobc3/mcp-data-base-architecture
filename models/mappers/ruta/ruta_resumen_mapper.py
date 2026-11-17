from models.dto.ruta.ruta_resumen_dto import RutaResumenDTO
from models.entity.resumenes.ruta_resumen import RutaResumen
from models.entity.ruta_entity import RutaEntity


class RutaResumenMapper:
    @staticmethod
    def toResumen(ruta: RutaEntity) -> RutaResumen:
        return RutaResumen(
            ruta_id=ruta._id,
            nombre_ruta=ruta.nombre,
        )

    @staticmethod
    def toResponseDTO(resumen: RutaResumen) -> RutaResumenDTO:
        return RutaResumenDTO(
            ruta_id=resumen.ruta_id,
            nombre_ruta=resumen.nombre_ruta,
        )

    @staticmethod
    def toResponseDTOList(resumenes: list[RutaResumen]) -> list[RutaResumenDTO]:
        return [RutaResumenMapper.toResponseDTO(resumen) for resumen in resumenes]
