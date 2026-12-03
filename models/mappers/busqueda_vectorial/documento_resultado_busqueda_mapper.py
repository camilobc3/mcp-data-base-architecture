from models.dto.busqueda_vectorial.documento_resultado_dto import DocumentoResultadoBusquedaDTO
from models.entity.busqueda_vectorial.documento_resultado_busqueda_entity import (
    DocumentoResultadoBusquedaEntity,
)


class DocumentoResultadoBusquedaMapper:
    @staticmethod
    def toResponseDTO(
        entity: DocumentoResultadoBusquedaEntity,
    ) -> DocumentoResultadoBusquedaDTO:
        return DocumentoResultadoBusquedaDTO(
            documento_id=entity._id,
            doc_id=entity.doc_id,
            chunk_id=entity.chunk_id,
            titulo_seccion=entity.titulo_seccion,
            tipo_documento=entity.tipo_documento,
            modalidad=entity.modalidad,
            estrategia_chunking=entity.estrategia_chunking,
            tipo_dano_relacionado=entity.tipo_dano_relacionado,
            vehiculo_id=entity.vehiculo_id,
            estacion_id=entity.estacion_id,
            contenido_chunk=entity.contenido_chunk,
            score_similitud=entity.score,
        )

    @staticmethod
    def toResponseDTOList(
        entities: list[DocumentoResultadoBusquedaEntity],
    ) -> list[DocumentoResultadoBusquedaDTO]:
        return [
            DocumentoResultadoBusquedaMapper.toResponseDTO(entity)
            for entity in entities
        ]
