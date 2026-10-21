from models.dto.common_dto import DTOBase


class HorariosEntradaDTO(DTOBase):
    horario_id: int
    tipo_dia: str
    primer_servicio: str
    ultimo_servicio: str
    hora_pico_inicio: str
    hora_pico_fin: str
