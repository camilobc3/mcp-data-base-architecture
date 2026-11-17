from models.dto.imagen_metadata.imagen_metadata_entrada_dto import (
    ImagenMetadataEntradaDTO,
)
from models.dto.imagen_metadata.imagen_metadata_salida_dto import (
    ImagenMetadataSalidaDTO,
)
from models.entity.embebidos.imagen_metadata import ImagenMetadata


class ImagenMetadataMapper:
    @staticmethod
    def toEntity(dto: ImagenMetadataEntradaDTO) -> ImagenMetadata:
        return ImagenMetadata(
            estacion_id=dto.estacion_id,
            mantenimiento_id=dto.mantenimiento_id,
            resolucion=dto.resolucion,
            tamanio_kb=dto.tamanio_kb,
        )

    @staticmethod
    def toResponseDTO(entity: ImagenMetadata) -> ImagenMetadataSalidaDTO:
        return ImagenMetadataSalidaDTO(
            estacion_id=entity.estacion_id,
            mantenimiento_id=entity.mantenimiento_id,
            resolucion=entity.resolucion,
            tamanio_kb=entity.tamanio_kb,
        )

    @staticmethod
    def toResponseDTOList(
        entities: list[ImagenMetadata],
    ) -> list[ImagenMetadataSalidaDTO]:
        return [ImagenMetadataMapper.toResponseDTO(entity) for entity in entities]
