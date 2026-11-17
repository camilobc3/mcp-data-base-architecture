from models.dto.metro.metro_resumen_dto import MetroResumenDTO
from models.entity.resumenes.metro_resumen import MetroResumen


class MetroResumenMapper:
    @staticmethod
    def toResponseDTO(resumen: MetroResumen) -> MetroResumenDTO:
        return MetroResumenDTO(
            numero_vagones=resumen.numero_vagones,
            capacidad_vagon=resumen.capacidad_vagon,
        )

    @staticmethod
    def toResponseDTOList(resumenes: list[MetroResumen]) -> list[MetroResumenDTO]:
        return [MetroResumenMapper.toResponseDTO(resumen) for resumen in resumenes]
