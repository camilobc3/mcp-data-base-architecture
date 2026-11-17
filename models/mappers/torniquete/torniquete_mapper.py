from models.dto.torniquete.torniquete_entrada_dto import TorniqueteEntradaDTO
from models.dto.torniquete.torniquete_salida_dto import TorniqueteSalidaDTO
from models.entity.embebidos.torniquete_entity import TorniqueteEntity


class TorniqueteMapper:
    @staticmethod
    def toEntity(dto: TorniqueteEntradaDTO) -> TorniqueteEntity:
        return TorniqueteEntity(
            torniquete_id=dto.torniquete_id,
            marca=dto.marca,
            estado=dto.estado,
        )

    @staticmethod
    def toResponseDTO(entity: TorniqueteEntity) -> TorniqueteSalidaDTO:
        return TorniqueteSalidaDTO(
            torniquete_id=entity.torniquete_id,
            marca=entity.marca,
            estado=entity.estado,
        )

    @staticmethod
    def toResponseDTOList(
        entities: list[TorniqueteEntity],
    ) -> list[TorniqueteSalidaDTO]:
        return [TorniqueteMapper.toResponseDTO(entity) for entity in entities]
