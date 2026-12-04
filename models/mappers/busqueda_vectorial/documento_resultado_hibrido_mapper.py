from models.dto.busqueda_vectorial.documento_resultado_hibrido_dto import (
    DocumentoResultadoHibridoDTO,
)
from models.entity.busqueda_vectorial.documento_resultado_hibrido_entity import (
    DocumentoResultadoHibridoEntity,
)


class DocumentoResultadoHibridoMapper:
    @staticmethod
    def toResponseDTO(
        entity: DocumentoResultadoHibridoEntity,
    ) -> DocumentoResultadoHibridoDTO:
        return DocumentoResultadoHibridoDTO(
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
            score_vectorial=entity.score_vectorial,
            posicion_vectorial=entity.posicion_vectorial,
            score_textual=entity.score_textual,
            posicion_textual=entity.posicion_textual,
            score_hibrido=entity.score_hibrido,
        )

    @staticmethod
    def toResponseDTOList(
        entities: list[DocumentoResultadoHibridoEntity],
    ) -> list[DocumentoResultadoHibridoDTO]:
        return [
            DocumentoResultadoHibridoMapper.toResponseDTO(entity)
            for entity in entities
        ]
