from models.dto.horarios.horarios_entrada_dto import HorariosEntradaDTO
from models.dto.horarios.horarios_salida_dto import HorariosSalidaDTO
from models.entity.resumenes.horarios_resumen import HorariosResumen


class HorariosMapper:
    @staticmethod
    def toEntity(dto: HorariosEntradaDTO) -> HorariosResumen:
        return HorariosResumen(
            horario_id=dto.horario_id,
            tipo_dia=dto.tipo_dia,
            primer_servicio=dto.primer_servicio,
            ultimo_servicio=dto.ultimo_servicio,
            hora_pico_inicio=dto.hora_pico_inicio,
            hora_pico_fin=dto.hora_pico_fin,
        )

    @staticmethod
    def toResponseDTO(entity: HorariosResumen) -> HorariosSalidaDTO:
        return HorariosSalidaDTO(
            horario_id=entity.horario_id,
            tipo_dia=entity.tipo_dia,
            primer_servicio=entity.primer_servicio,
            ultimo_servicio=entity.ultimo_servicio,
            hora_pico_inicio=entity.hora_pico_inicio,
            hora_pico_fin=entity.hora_pico_fin,
        )

    @staticmethod
    def toResponseDTOList(
        entities: list[HorariosResumen],
    ) -> list[HorariosSalidaDTO]:
        return [HorariosMapper.toResponseDTO(entity) for entity in entities]
