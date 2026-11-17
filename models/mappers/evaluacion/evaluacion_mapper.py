from models.dto.evaluacion.evaluacion_entrada_dto import EvaluacionEntradaDTO
from models.dto.evaluacion.evaluacion_salida_dto import EvaluacionSalidaDTO
from models.entity.evaluacion_entity import EvaluacionEntity
from models.mappers.evaluacion_metricas.evaluacion_metricas_mapper import EvaluacionMetricasMapper


class EvaluacionMapper:
    @staticmethod
    def toEntity(dto: EvaluacionEntradaDTO, *, entity_id: int) -> EvaluacionEntity:
        return EvaluacionEntity(
            _id=entity_id,
            consulta_id=dto.consulta_id,
            estrategia_chunking=dto.estrategia_chunking,
            metricas=EvaluacionMetricasMapper.toEntity(dto.metricas),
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
            metricas=EvaluacionMetricasMapper.toResponseDTO(entity.metricas),
            avg_text_score=entity.avg_text_score,
            avg_image_score=entity.avg_image_score,
            score_global=entity.score_global,
            modelo_eval=entity.modelo_eval,
            fecha=entity.fecha,
        )

    @staticmethod
    def toResponseDTOList(entities: list[EvaluacionEntity]) -> list[EvaluacionSalidaDTO]:
        return [EvaluacionMapper.toResponseDTO(entity) for entity in entities]
