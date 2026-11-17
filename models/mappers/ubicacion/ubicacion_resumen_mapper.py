from models.dto.ubicacion.ubicacion_resumen_dto import UbicacionResumenDTO
from models.entity.resumenes.ubicacion_resumen import UbicacionResumen


class UbicacionResumenMapper:
    @staticmethod
    def toResponseDTO(resumen: UbicacionResumen) -> UbicacionResumenDTO:
        return UbicacionResumenDTO(
            latitud=resumen.latitud,
            longitud=resumen.longitud,
        )

    @staticmethod
    def toResponseDTOList(
        resumenes: list[UbicacionResumen],
    ) -> list[UbicacionResumenDTO]:
        return [UbicacionResumenMapper.toResponseDTO(resumen) for resumen in resumenes]
