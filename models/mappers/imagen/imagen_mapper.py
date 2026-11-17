from models.dto.imagen.imagen_entrada_dto import ImagenEntradaDTO
from models.dto.imagen.imagen_salida_dto import ImagenSalidaDTO
from models.entity.imagen_entity import ImagenEntity
from models.mappers.imagen_metadata.imagen_metadata_mapper import ImagenMetadataMapper


class ImagenMapper:
    @staticmethod
    def toEntity(dto: ImagenEntradaDTO, *, entity_id: int) -> ImagenEntity:
        return ImagenEntity(
            _id=entity_id,
            codigo_imagen=dto.codigo_imagen,
            titulo=dto.titulo,
            descripcion=dto.descripcion,
            url_storage=dto.url_storage,
            mime_type=dto.mime_type,
            etiquetas=dto.etiquetas,
            embedding_imagen=dto.embedding_imagen,
            embedding_texto=dto.embedding_texto,
            modelo_embedding=dto.modelo_embedding,
            fecha_ingesta=dto.fecha_ingesta,
            metadata=ImagenMetadataMapper.toEntity(dto.metadata),
        )

    @staticmethod
    def toResponseDTO(entity: ImagenEntity) -> ImagenSalidaDTO:
        if entity._id is None:
            raise ValueError("La imagen todavia no tiene ID")
        return ImagenSalidaDTO(
            id=entity._id,
            codigo_imagen=entity.codigo_imagen,
            titulo=entity.titulo,
            descripcion=entity.descripcion,
            url_storage=entity.url_storage,
            mime_type=entity.mime_type,
            etiquetas=entity.etiquetas,
            embedding_imagen=entity.embedding_imagen,
            embedding_texto=entity.embedding_texto,
            modelo_embedding=entity.modelo_embedding,
            fecha_ingesta=entity.fecha_ingesta,
            metadata=ImagenMetadataMapper.toResponseDTO(entity.metadata),
        )

    @staticmethod
    def toResponseDTOList(entities: list[ImagenEntity]) -> list[ImagenSalidaDTO]:
        return [ImagenMapper.toResponseDTO(entity) for entity in entities]
