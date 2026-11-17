from models.dto.estacion.estacion_entrada_dto import EstacionEntradaDTO
from models.dto.estacion.estacion_salida_dto import EstacionSalidaDTO
from models.entity.estacion_entity import EstacionEntity
from models.mappers.torniquete.torniquete_mapper import TorniqueteMapper
from models.mappers.ubicacion.ubicacion_mapper import UbicacionMapper
from models.mappers.ubicacion.ubicacion_resumen_mapper import UbicacionResumenMapper


class EstacionMapper:
    @staticmethod
    def toEntity(dto: EstacionEntradaDTO, *, entity_id: int) -> EstacionEntity:
        return EstacionEntity(
            _id=entity_id,
            nombre=dto.nombre,
            direccion=dto.direccion,
            ubicacion=UbicacionMapper.toEntity(dto.ubicacion),
            tiene_accesibilidad=dto.tiene_accesibilidad,
            estado=dto.estado,
            torniquetes=[
                TorniqueteMapper.toEntity(torniquete)
                for torniquete in dto.torniquetes
            ],
        )

    @staticmethod
    def toResponseDTO(estacion: EstacionEntity) -> EstacionSalidaDTO:
        if estacion._id is None:
            raise ValueError("La estacion no tiene ID")

        return EstacionSalidaDTO(
            id=estacion._id,
            nombre=estacion.nombre,
            direccion=estacion.direccion,
            ubicacion=UbicacionResumenMapper.toResponseDTO(estacion.ubicacion),
            tiene_accesibilidad=estacion.tiene_accesibilidad,
            estado=estacion.estado,
            torniquetes=TorniqueteMapper.toResponseDTOList(estacion.torniquetes),
        )

    @staticmethod
    def toResponseDTOList(estaciones: list[EstacionEntity]) -> list[EstacionSalidaDTO]:
        return [EstacionMapper.toResponseDTO(estacion) for estacion in estaciones]
