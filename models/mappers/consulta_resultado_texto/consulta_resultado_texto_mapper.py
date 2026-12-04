from models.dto.consulta_resultado_texto.consulta_resultado_texto_entrada_dto import ConsultaResultadoTextoEntradaDTO
from models.dto.consulta_resultado_texto.consulta_resultado_texto_salida_dto import ConsultaResultadoTextoSalidaDTO
from models.entity.documento_chunk_entity import DocumentoChunkEntity
from models.entity.embebidos.consulta_resultado_texto import ConsultaResultadoTexto
from models.mappers.consulta_chunk_ref.consulta_chunk_ref_mapper import ConsultaChunkRefMapper


class ConsultaResultadoTextoMapper:
    @staticmethod
    def toEntity(
        dto: ConsultaResultadoTextoEntradaDTO, *, documento: DocumentoChunkEntity
    ) -> ConsultaResultadoTexto:
        return ConsultaResultadoTexto(
            tipo_resultado=dto.tipo_resultado,
            ranking=dto.ranking,
            score_similitud=dto.score_similitud,
            chunk_ref=ConsultaChunkRefMapper.toEntity(dto.chunk_ref, documento=documento),
            contenido_chunk=dto.contenido_chunk,
            score_vectorial=dto.score_vectorial,
            posicion_vectorial=dto.posicion_vectorial,
            score_textual=dto.score_textual,
            posicion_textual=dto.posicion_textual,
            score_hibrido=dto.score_hibrido,
        )

    @staticmethod
    def toResponseDTO(entity: ConsultaResultadoTexto) -> ConsultaResultadoTextoSalidaDTO:
        return ConsultaResultadoTextoSalidaDTO(
            tipo_resultado=entity.tipo_resultado,
            ranking=entity.ranking,
            score_similitud=entity.score_similitud,
            chunk_ref=ConsultaChunkRefMapper.toResponseDTO(entity.chunk_ref),
            contenido_chunk=entity.contenido_chunk,
            score_vectorial=entity.score_vectorial,
            posicion_vectorial=entity.posicion_vectorial,
            score_textual=entity.score_textual,
            posicion_textual=entity.posicion_textual,
            score_hibrido=entity.score_hibrido,
        )

    @staticmethod
    def toResponseDTOList(entities: list[ConsultaResultadoTexto]) -> list[ConsultaResultadoTextoSalidaDTO]:
        return [ConsultaResultadoTextoMapper.toResponseDTO(entity) for entity in entities]
