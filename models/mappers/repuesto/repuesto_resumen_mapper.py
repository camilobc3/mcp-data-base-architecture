from models.dto.repuesto.repuesto_resumen_dto import RepuestoResumenDTO
from models.entity.resumenes.repuesto_resumen import RepuestoResumen


class RepuestoResumenMapper:
    @staticmethod
    def toResponseDTO(resumen: RepuestoResumen) -> RepuestoResumenDTO:
        return RepuestoResumenDTO(
            repuesto_id=resumen.repuesto_id,
            nombre=resumen.nombre,
            cantidad=resumen.cantidad,
            costo_unitario=resumen.costo_unitario,
        )

    @staticmethod
    def toResponseDTOList(resumenes: list[RepuestoResumen]) -> list[RepuestoResumenDTO]:
        return [RepuestoResumenMapper.toResponseDTO(resumen) for resumen in resumenes]
