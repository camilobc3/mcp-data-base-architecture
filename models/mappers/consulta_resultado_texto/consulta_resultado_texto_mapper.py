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
        )

    @staticmethod
    def toResponseDTO(entity: ConsultaResultadoTexto) -> ConsultaResultadoTextoSalidaDTO:
        return ConsultaResultadoTextoSalidaDTO(
            tipo_resultado=entity.tipo_resultado,
            ranking=entity.ranking,
            score_similitud=entity.score_similitud,
            chunk_ref=ConsultaChunkRefMapper.toResponseDTO(entity.chunk_ref),
            contenido_chunk=entity.contenido_chunk,
        )

    @staticmethod
    def toResponseDTOList(entities: list[ConsultaResultadoTexto]) -> list[ConsultaResultadoTextoSalidaDTO]:
        return [ConsultaResultadoTextoMapper.toResponseDTO(entity) for entity in entities]
