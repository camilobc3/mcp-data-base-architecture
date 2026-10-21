from models.dto.common_dto import DTOBase


class ImagenMetadataEntradaDTO(DTOBase):
    estacion_id: int | None
    mantenimiento_id: int | None
    resolucion: str
    tamanio_kb: int
