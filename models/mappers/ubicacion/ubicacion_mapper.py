from models.dto.ubicacion.ubicacion_entrada_dto import UbicacionEntradaDTO
from models.dto.ubicacion.ubicacion_salida_dto import UbicacionSalidaDTO
from models.entity.resumenes.ubicacion_resumen import UbicacionResumen


class UbicacionMapper:
    @staticmethod
    def toEntity(dto: UbicacionEntradaDTO) -> UbicacionResumen:
        return UbicacionResumen(
            latitud=dto.latitud,
            longitud=dto.longitud,
        )

    @staticmethod
    def toResponseDTO(entity: UbicacionResumen) -> UbicacionSalidaDTO:
        return UbicacionSalidaDTO(
            latitud=entity.latitud,
            longitud=entity.longitud,
        )

    @staticmethod
    def toResponseDTOList(
        entities: list[UbicacionResumen],
    ) -> list[UbicacionSalidaDTO]:
        return [UbicacionMapper.toResponseDTO(entity) for entity in entities]
