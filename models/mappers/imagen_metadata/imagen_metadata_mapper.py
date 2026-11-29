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
            modalidad=dto.modalidad,
            tipo_dano=dto.tipo_dano,
            vehiculo_id=dto.vehiculo_id,
            mantenimiento_id=dto.mantenimiento_id,
            estacion_id=dto.estacion_id,
        )

    @staticmethod
    def toResponseDTO(entity: ImagenMetadata) -> ImagenMetadataSalidaDTO:
        return ImagenMetadataSalidaDTO(
            modalidad=entity.modalidad,
            tipo_dano=entity.tipo_dano,
            vehiculo_id=entity.vehiculo_id,
            mantenimiento_id=entity.mantenimiento_id,
            estacion_id=entity.estacion_id,
        )

    @staticmethod
    def toResponseDTOList(
        entities: list[ImagenMetadata],
    ) -> list[ImagenMetadataSalidaDTO]:
        return [ImagenMetadataMapper.toResponseDTO(entity) for entity in entities]
