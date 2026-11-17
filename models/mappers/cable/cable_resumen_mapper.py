from models.dto.cable.cable_resumen_dto import CableResumenDTO
from models.entity.resumenes.cable_resumen import CableResumen


class CableResumenMapper:
    @staticmethod
    def toResponseDTO(resumen: CableResumen) -> CableResumenDTO:
        return CableResumenDTO(
            numero_cabina=resumen.numero_cabina,
            peso_max_kg=resumen.peso_max_kg,
        )

    @staticmethod
    def toResponseDTOList(resumenes: list[CableResumen]) -> list[CableResumenDTO]:
        return [CableResumenMapper.toResponseDTO(resumen) for resumen in resumenes]
