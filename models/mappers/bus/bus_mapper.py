from models.dto.bus.bus_entrada_dto import BusEntradaDTO
from models.dto.bus.bus_salida_dto import BusSalidaDTO
from models.entity.resumenes.bus_resumen import BusResumen


class BusMapper:
    @staticmethod
    def toEntity(dto: BusEntradaDTO) -> BusResumen:
        return BusResumen(
            placa=dto.placa,
            combustible=dto.combustible,
        )

    @staticmethod
    def toResponseDTO(entity: BusResumen) -> BusSalidaDTO:
        return BusSalidaDTO(
            placa=entity.placa,
            combustible=entity.combustible,
        )

    @staticmethod
    def toResponseDTOList(entities: list[BusResumen]) -> list[BusSalidaDTO]:
        return [BusMapper.toResponseDTO(entity) for entity in entities]
