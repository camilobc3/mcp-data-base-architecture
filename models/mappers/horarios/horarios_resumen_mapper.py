from models.dto.horarios.horarios_resumen_dto import HorariosResumenDTO
from models.entity.resumenes.horarios_resumen import HorariosResumen


class HorariosResumenMapper:
    @staticmethod
    def toResponseDTO(resumen: HorariosResumen) -> HorariosResumenDTO:
        return HorariosResumenDTO(
            horario_id=resumen.horario_id,
            tipo_dia=resumen.tipo_dia,
            primer_servicio=resumen.primer_servicio,
            ultimo_servicio=resumen.ultimo_servicio,
            hora_pico_inicio=resumen.hora_pico_inicio,
            hora_pico_fin=resumen.hora_pico_fin,
        )

    @staticmethod
    def toResponseDTOList(resumenes: list[HorariosResumen]) -> list[HorariosResumenDTO]:
        return [HorariosResumenMapper.toResponseDTO(resumen) for resumen in resumenes]
