from models.dto.consulta_chunk_ref.consulta_chunk_ref_entrada_dto import ConsultaChunkRefEntradaDTO
from models.dto.consulta_chunk_ref.consulta_chunk_ref_salida_dto import ConsultaChunkRefSalidaDTO
from models.entity.documento_entity import DocumentoEntity
from models.entity.embebidos.consulta_chunk_ref import ConsultaChunkRef


class ConsultaChunkRefMapper:
    @staticmethod
    def toEntity(
        dto: ConsultaChunkRefEntradaDTO, *, documento: DocumentoEntity
    ) -> ConsultaChunkRef:
        return ConsultaChunkRef(
            documento_id=dto.documento_id,
            doc_id=documento.doc_id,
            codigo_doc=documento.codigo_doc,
        )

    @staticmethod
    def toResponseDTO(entity: ConsultaChunkRef) -> ConsultaChunkRefSalidaDTO:
        return ConsultaChunkRefSalidaDTO(
            documento_id=entity.documento_id,
            doc_id=entity.doc_id,
            codigo_doc=entity.codigo_doc,
        )

    @staticmethod
    def toResponseDTOList(entities: list[ConsultaChunkRef]) -> list[ConsultaChunkRefSalidaDTO]:
        return [ConsultaChunkRefMapper.toResponseDTO(entity) for entity in entities]
