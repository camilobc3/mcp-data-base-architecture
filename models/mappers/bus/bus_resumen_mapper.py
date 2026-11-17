from models.dto.bus.bus_resumen_dto import BusResumenDTO
from models.entity.resumenes.bus_resumen import BusResumen


class BusResumenMapper:
    @staticmethod
    def toResponseDTO(resumen: BusResumen) -> BusResumenDTO:
        return BusResumenDTO(
            placa=resumen.placa,
            combustible=resumen.combustible,
        )

    @staticmethod
    def toResponseDTOList(resumenes: list[BusResumen]) -> list[BusResumenDTO]:
        return [BusResumenMapper.toResponseDTO(resumen) for resumen in resumenes]
