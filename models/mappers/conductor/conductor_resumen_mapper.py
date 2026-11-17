from models.dto.conductor.conductor_resumen_dto import ConductorResumenDTO
from models.entity.conductor_entity import ConductorEntity
from models.entity.resumenes.conductor_resumen import ConductorResumen


class ConductorResumenMapper:
    @staticmethod
    def toResumen(conductor: ConductorEntity) -> ConductorResumen:
        return ConductorResumen(
            conductor_id=conductor._id,
            nombre=conductor.nombre,
            licencia=conductor.licencia,
        )

    @staticmethod
    def toResponseDTO(resumen: ConductorResumen) -> ConductorResumenDTO:
        return ConductorResumenDTO(
            conductor_id=resumen.conductor_id,
            nombre=resumen.nombre,
            licencia=resumen.licencia,
        )

    @staticmethod
    def toResponseDTOList(
        resumenes: list[ConductorResumen],
    ) -> list[ConductorResumenDTO]:
        return [ConductorResumenMapper.toResponseDTO(resumen) for resumen in resumenes]
