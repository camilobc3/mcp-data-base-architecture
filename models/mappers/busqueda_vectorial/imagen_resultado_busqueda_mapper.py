from models.dto.busqueda_vectorial.imagen_resultado_dto import ImagenResultadoBusquedaDTO
from models.entity.busqueda_vectorial.imagen_resultado_busqueda_entity import (
    ImagenResultadoBusquedaEntity,
)
from models.mappers.imagen_metadata.imagen_metadata_mapper import ImagenMetadataMapper


class ImagenResultadoBusquedaMapper:
    @staticmethod
    def toResponseDTO(entity: ImagenResultadoBusquedaEntity) -> ImagenResultadoBusquedaDTO:
        return ImagenResultadoBusquedaDTO(
            imagen_id=entity._id,
            codigo_imagen=entity.codigo_imagen,
            titulo=entity.titulo,
            descripcion=entity.descripcion,
            url_storage=entity.url_storage,
            mime_type=entity.mime_type,
            etiquetas=entity.etiquetas,
            metadata=ImagenMetadataMapper.toResponseDTO(entity.metadata),
            score_similitud=entity.score,
        )

    @staticmethod
    def toResponseDTOList(
        entities: list[ImagenResultadoBusquedaEntity],
    ) -> list[ImagenResultadoBusquedaDTO]:
        return [ImagenResultadoBusquedaMapper.toResponseDTO(entity) for entity in entities]
