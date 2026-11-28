from models.dto.documento_original.documento_original_entrada_dto import DocumentoOriginalEntradaDTO
from models.dto.documento_original.documento_original_salida_dto import DocumentoOriginalSalidaDTO
from models.entity.documento_original_entity import DocumentoOriginalEntity


class DocumentoOriginalMapper:
    @staticmethod
    def toEntity(dto: DocumentoOriginalEntradaDTO, *, entity_id: int) -> DocumentoOriginalEntity:
        return DocumentoOriginalEntity(
            _id=entity_id,
            doc_id=dto.doc_id,
            titulo=dto.titulo,
            tipo_documento=dto.tipo_documento,
            modalidad=dto.modalidad,
            version=dto.version,
            fecha_publicacion=dto.fecha_publicacion,
            url_fuente=dto.url_fuente,
            contenido_completo=dto.contenido_completo,
        )

    @staticmethod
    def toResponseDTO(entity: DocumentoOriginalEntity) -> DocumentoOriginalSalidaDTO:
        return DocumentoOriginalSalidaDTO(
            _id=entity._id,
            doc_id=entity.doc_id,
            titulo=entity.titulo,
            tipo_documento=entity.tipo_documento,
            modalidad=entity.modalidad,
            version=entity.version,
            fecha_publicacion=entity.fecha_publicacion,
            url_fuente=entity.url_fuente,
            contenido_completo=entity.contenido_completo,
        )

    @staticmethod
    def toResponseDTOList(
        entities: list[DocumentoOriginalEntity],
    ) -> list[DocumentoOriginalSalidaDTO]:
        return [DocumentoOriginalMapper.toResponseDTO(entity) for entity in entities]
