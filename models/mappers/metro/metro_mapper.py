from models.dto.metro.metro_entrada_dto import MetroEntradaDTO
from models.dto.metro.metro_salida_dto import MetroSalidaDTO
from models.entity.resumenes.metro_resumen import MetroResumen


class MetroMapper:
    @staticmethod
    def toEntity(dto: MetroEntradaDTO) -> MetroResumen:
        return MetroResumen(
            numero_vagones=dto.numero_vagones,
            capacidad_vagon=dto.capacidad_vagon,
        )

    @staticmethod
    def toResponseDTO(entity: MetroResumen) -> MetroSalidaDTO:
        return MetroSalidaDTO(
            numero_vagones=entity.numero_vagones,
            capacidad_vagon=entity.capacidad_vagon,
        )

    @staticmethod
    def toResponseDTOList(entities: list[MetroResumen]) -> list[MetroSalidaDTO]:
        return [MetroMapper.toResponseDTO(entity) for entity in entities]
