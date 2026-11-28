from models.dto.consulta_ejecucion.consulta_ejecucion_entrada_dto import ConsultaEjecucionEntradaDTO
from models.dto.consulta_ejecucion.consulta_ejecucion_salida_dto import ConsultaEjecucionSalidaDTO
from models.entity.documento_chunk_entity import DocumentoChunkEntity
from models.entity.embebidos.consulta_ejecucion import ConsultaEjecucion
from models.entity.imagen_entity import ImagenEntity
from models.mappers.consulta_resultado.consulta_resultado_mapper import ConsultaResultadoMapper


class ConsultaEjecucionMapper:
    @staticmethod
    def toEntity(
        dto: ConsultaEjecucionEntradaDTO,
        *,
        documentos_por_id: dict[int, DocumentoChunkEntity],
        imagenes_por_id: dict[int, ImagenEntity],
    ) -> ConsultaEjecucion:
        return ConsultaEjecucion(
            estrategia_chunking=dto.estrategia_chunking,
            top_k_text=dto.top_k_text,
            top_k_images=dto.top_k_images,
            respuesta_generada=dto.respuesta_generada,
            resultados=[
                ConsultaResultadoMapper.toEntity(
                    resultado,
                    documentos_por_id=documentos_por_id,
                    imagenes_por_id=imagenes_por_id,
                )
                for resultado in dto.resultados
            ],
        )

    @staticmethod
    def toResponseDTO(entity: ConsultaEjecucion) -> ConsultaEjecucionSalidaDTO:
        return ConsultaEjecucionSalidaDTO(
            estrategia_chunking=entity.estrategia_chunking,
            top_k_text=entity.top_k_text,
            top_k_images=entity.top_k_images,
            respuesta_generada=entity.respuesta_generada,
            resultados=ConsultaResultadoMapper.toResponseDTOList(entity.resultados),
        )

    @staticmethod
    def toResponseDTOList(entities: list[ConsultaEjecucion]) -> list[ConsultaEjecucionSalidaDTO]:
        return [ConsultaEjecucionMapper.toResponseDTO(entity) for entity in entities]
