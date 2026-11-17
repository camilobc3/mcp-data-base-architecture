from models.dto.documento.documento_entrada_dto import DocumentoEntradaDTO
from models.dto.documento.documento_salida_dto import DocumentoSalidaDTO
from models.entity.documento_entity import DocumentoEntity
from models.mappers.documento_metadata.documento_metadata_mapper import DocumentoMetadataMapper


class DocumentoMapper:
    @staticmethod
    def toEntity(dto: DocumentoEntradaDTO, *, entity_id: int) -> DocumentoEntity:
        return DocumentoEntity(
            _id=entity_id,
            doc_id=dto.doc_id,
            chunk_id=dto.chunk_id,
            codigo_doc=dto.codigo_doc,
            estrategia_chunking=dto.estrategia_chunking,
            titulo=dto.titulo,
            contenido_texto=dto.contenido_texto,
            texto_chunk=dto.texto_chunk,
            embedding=dto.embedding,
            modelo_embedding=dto.modelo_embedding,
            n_chars=dto.n_chars,
            n_tokens_aprox=dto.n_tokens_aprox,
            idioma=dto.idioma,
            fuente=dto.fuente,
            fecha=dto.fecha,
            metadata=DocumentoMetadataMapper.toEntity(dto.metadata),
        )

    @staticmethod
    def toResponseDTO(entity: DocumentoEntity) -> DocumentoSalidaDTO:
        if entity._id is None:
            raise ValueError("El documento todavia no tiene ID")
        return DocumentoSalidaDTO(
            id=entity._id,
            doc_id=entity.doc_id,
            chunk_id=entity.chunk_id,
            codigo_doc=entity.codigo_doc,
            estrategia_chunking=entity.estrategia_chunking,
            titulo=entity.titulo,
            contenido_texto=entity.contenido_texto,
            texto_chunk=entity.texto_chunk,
            embedding=entity.embedding,
            modelo_embedding=entity.modelo_embedding,
            n_chars=entity.n_chars,
            n_tokens_aprox=entity.n_tokens_aprox,
            idioma=entity.idioma,
            fuente=entity.fuente,
            fecha=entity.fecha,
            metadata=DocumentoMetadataMapper.toResponseDTO(entity.metadata),
        )

    @staticmethod
    def toResponseDTOList(entities: list[DocumentoEntity]) -> list[DocumentoSalidaDTO]:
        return [DocumentoMapper.toResponseDTO(entity) for entity in entities]
