from models.dto.cable.cable_entrada_dto import CableEntradaDTO
from models.dto.cable.cable_salida_dto import CableSalidaDTO
from models.entity.resumenes.cable_resumen import CableResumen


class CableMapper:
    @staticmethod
    def toEntity(dto: CableEntradaDTO) -> CableResumen:
        return CableResumen(
            numero_cabina=dto.numero_cabina,
            peso_max_kg=dto.peso_max_kg,
        )

    @staticmethod
    def toResponseDTO(entity: CableResumen) -> CableSalidaDTO:
        return CableSalidaDTO(
            numero_cabina=entity.numero_cabina,
            peso_max_kg=entity.peso_max_kg,
        )

    @staticmethod
    def toResponseDTOList(entities: list[CableResumen]) -> list[CableSalidaDTO]:
        return [CableMapper.toResponseDTO(entity) for entity in entities]
