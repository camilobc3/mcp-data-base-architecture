from models.dto.evaluacion.evaluacion_entrada_dto import EvaluacionEntradaDTO
from models.dto.evaluacion.evaluacion_salida_dto import EvaluacionSalidaDTO
from models.entity.evaluacion_entity import EvaluacionEntity
from models.mappers.evaluacion_metricas.evaluacion_metricas_mapper import EvaluacionMetricasMapper
from models.entity.documento_chunk_entity import DocumentoChunkEntity
from models.entity.imagen_entity import ImagenEntity
from models.mappers.consulta_resultado.consulta_resultado_mapper import ConsultaResultadoMapper


class EvaluacionMapper:
    @staticmethod
    def toEntity(
        dto: EvaluacionEntradaDTO,
        *,
        entity_id: int,
        documentos_por_id: dict[int, DocumentoChunkEntity],
        imagenes_por_id: dict[int, ImagenEntity],
    ) -> EvaluacionEntity:
        return EvaluacionEntity(
            _id=entity_id,
            consulta_id=dto.consulta_id,
            estrategia_chunking=dto.estrategia_chunking,
            tipo_busqueda=dto.tipo_busqueda,
            run_id=dto.run_id,
            resultados=[
                ConsultaResultadoMapper.toEntity(
                    resultado,
                    documentos_por_id=documentos_por_id,
                    imagenes_por_id=imagenes_por_id,
                )
                for resultado in dto.resultados
            ],
            respuesta_generada=dto.respuesta_generada,
            evidencia_suficiente=dto.evidencia_suficiente,
            modelo_respuesta=dto.modelo_respuesta,
            metricas=(
                EvaluacionMetricasMapper.toEntity(dto.metricas)
                if dto.metricas is not None
                else None
            ),
            avg_text_score=dto.avg_text_score,
            avg_image_score=dto.avg_image_score,
            score_global=dto.score_global,
            modelo_eval=dto.modelo_eval,
            fecha=dto.fecha,
        )

    @staticmethod
    def toResponseDTO(entity: EvaluacionEntity) -> EvaluacionSalidaDTO:
        if entity._id is None:
            raise ValueError("La evaluacion todavia no tiene ID")
        return EvaluacionSalidaDTO(
            id=entity._id,
            consulta_id=entity.consulta_id,
            estrategia_chunking=entity.estrategia_chunking,
            tipo_busqueda=entity.tipo_busqueda,
            run_id=entity.run_id,
            resultados=ConsultaResultadoMapper.toResponseDTOList(entity.resultados),
            respuesta_generada=entity.respuesta_generada,
            evidencia_suficiente=entity.evidencia_suficiente,
            modelo_respuesta=entity.modelo_respuesta,
            metricas=(
                EvaluacionMetricasMapper.toResponseDTO(entity.metricas)
                if entity.metricas is not None
                else None
            ),
            avg_text_score=entity.avg_text_score,
            avg_image_score=entity.avg_image_score,
            score_global=entity.score_global,
            modelo_eval=entity.modelo_eval,
            fecha=entity.fecha,
        )

    @staticmethod
    def toResponseDTOList(entities: list[EvaluacionEntity]) -> list[EvaluacionSalidaDTO]:
        return [EvaluacionMapper.toResponseDTO(entity) for entity in entities]
