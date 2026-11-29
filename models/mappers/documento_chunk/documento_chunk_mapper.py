from models.dto.documento_chunk.documento_chunk_entrada_dto import DocumentoChunkEntradaDTO
from models.dto.documento_chunk.documento_chunk_salida_dto import DocumentoChunkSalidaDTO
from models.entity.documento_chunk_entity import DocumentoChunkEntity


class DocumentoChunkMapper:
    @staticmethod
    def toEntity(dto: DocumentoChunkEntradaDTO, *, entity_id: int) -> DocumentoChunkEntity:
        return DocumentoChunkEntity(
            _id=entity_id,
            chunk_id=dto.chunk_id,
            doc_id=dto.doc_id,
            orden_chunk=dto.orden_chunk,
            titulo_seccion=dto.titulo_seccion,
            tipo_documento=dto.tipo_documento,
            modalidad=dto.modalidad,
            estrategia_chunking=dto.estrategia_chunking,
            modelo_embedding=dto.modelo_embedding,
            tipo_dano_relacionado=dto.tipo_dano_relacionado,
            vehiculo_id=dto.vehiculo_id,
            estacion_id=dto.estacion_id,
            contenido_chunk=dto.contenido_chunk,
            embedding=dto.embedding,
        )

    @staticmethod
    def toResponseDTO(entity: DocumentoChunkEntity) -> DocumentoChunkSalidaDTO:
        return DocumentoChunkSalidaDTO(
            _id=entity._id,
            chunk_id=entity.chunk_id,
            doc_id=entity.doc_id,
            orden_chunk=entity.orden_chunk,
            titulo_seccion=entity.titulo_seccion,
            tipo_documento=entity.tipo_documento,
            modalidad=entity.modalidad,
            estrategia_chunking=entity.estrategia_chunking,
            modelo_embedding=entity.modelo_embedding,
            tipo_dano_relacionado=entity.tipo_dano_relacionado,
            vehiculo_id=entity.vehiculo_id,
            estacion_id=entity.estacion_id,
            contenido_chunk=entity.contenido_chunk,
            embedding=entity.embedding,
        )

    @staticmethod
    def toResponseDTOList(
        entities: list[DocumentoChunkEntity],
    ) -> list[DocumentoChunkSalidaDTO]:
        return [DocumentoChunkMapper.toResponseDTO(entity) for entity in entities]
