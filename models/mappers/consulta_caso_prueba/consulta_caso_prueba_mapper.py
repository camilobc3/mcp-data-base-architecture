from models.dto.consulta_caso_prueba.consulta_caso_prueba_entrada_dto import ConsultaCasoPruebaEntradaDTO
from models.dto.consulta_caso_prueba.consulta_caso_prueba_salida_dto import ConsultaCasoPruebaSalidaDTO
from models.entity.embebidos.consulta_caso_prueba import ConsultaCasoPrueba


class ConsultaCasoPruebaMapper:
    @staticmethod
    def toEntity(dto: ConsultaCasoPruebaEntradaDTO) -> ConsultaCasoPrueba:
        return ConsultaCasoPrueba(
            codigo=dto.codigo,
            ground_truth=dto.ground_truth,
            caso_uso=dto.caso_uso,
            involucra=dto.involucra,
            criterio_evaluacion=dto.criterio_evaluacion,
            comportamiento_esperado=dto.comportamiento_esperado,
        )

    @staticmethod
    def toResponseDTO(entity: ConsultaCasoPrueba) -> ConsultaCasoPruebaSalidaDTO:
        return ConsultaCasoPruebaSalidaDTO(
            codigo=entity.codigo,
            ground_truth=entity.ground_truth,
            caso_uso=entity.caso_uso,
            involucra=entity.involucra,
            criterio_evaluacion=entity.criterio_evaluacion,
            comportamiento_esperado=entity.comportamiento_esperado,
        )

    @staticmethod
    def toResponseDTOList(entities: list[ConsultaCasoPrueba]) -> list[ConsultaCasoPruebaSalidaDTO]:
        return [ConsultaCasoPruebaMapper.toResponseDTO(entity) for entity in entities]
