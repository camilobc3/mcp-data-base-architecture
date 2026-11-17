from models.dto.tarifa.tarifa_entrada_dto import TarifaEntradaDTO
from models.dto.tarifa.tarifa_salida_dto import TarifaSalidaDTO
from models.entity.embebidos.tarifa_entity import TarifaEntity


class TarifaMapper:
    @staticmethod
    def toEntity(dto: TarifaEntradaDTO) -> TarifaEntity:
        return TarifaEntity(
            tipo_usuario=dto.tipo_usuario,
            valor=dto.valor,
            valor_integracion=dto.valor_integracion,
            vigencia_desde=dto.vigencia_desde,
            vigencia_hasta=dto.vigencia_hasta,
        )

    @staticmethod
    def toResponseDTO(entity: TarifaEntity) -> TarifaSalidaDTO:
        return TarifaSalidaDTO(
            tipo_usuario=entity.tipo_usuario,
            valor=entity.valor,
            valor_integracion=entity.valor_integracion,
            vigencia_desde=entity.vigencia_desde,
            vigencia_hasta=entity.vigencia_hasta,
        )

    @staticmethod
    def toResponseDTOList(entities: list[TarifaEntity]) -> list[TarifaSalidaDTO]:
        return [TarifaMapper.toResponseDTO(entity) for entity in entities]
