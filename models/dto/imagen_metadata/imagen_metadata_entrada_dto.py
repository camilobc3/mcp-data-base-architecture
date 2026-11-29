from models.dto.common_dto import DTOBase


class ImagenMetadataEntradaDTO(DTOBase):
    modalidad: str
    tipo_dano: str
    vehiculo_id: int | None
    mantenimiento_id: int | None
    estacion_id: int | None
