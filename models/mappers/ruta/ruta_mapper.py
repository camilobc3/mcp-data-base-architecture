from models.dto.ruta.ruta_entrada_dto import RutaEntradaDTO
from models.dto.ruta.ruta_salida_dto import RutaSalidaDTO
from models.entity.estacion_entity import EstacionEntity
from models.entity.ruta_entity import RutaEntity
from models.mappers.horarios.horarios_mapper import HorariosMapper
from models.mappers.horarios.horarios_resumen_mapper import HorariosResumenMapper
from models.mappers.tarifa.tarifa_mapper import TarifaMapper
from models.mappers.trayectos.trayectos_mapper import TrayectosMapper
from models.mappers.trayectos.trayectos_resumen_mapper import TrayectosResumenMapper


class RutaMapper:
    @staticmethod
    def toEntity(
        dto: RutaEntradaDTO,
        *,
        entity_id: int,
        estaciones_por_id: dict[int, EstacionEntity],
    ) -> RutaEntity:
        return RutaEntity(
            _id=entity_id,
            nombre=dto.nombre,
            modalidad=dto.modalidad,
            descripcion=dto.descripcion,
            estado=dto.estado,
            distancia_km=dto.distancia_km,
            horarios=[HorariosMapper.toEntity(horario) for horario in dto.horarios],
            trayectos=[
                TrayectosMapper.toEntity(
                    trayecto, estacion=estaciones_por_id[trayecto.estacion_id]
                )
                for trayecto in dto.trayectos
            ],
            tarifas=[TarifaMapper.toEntity(tarifa) for tarifa in dto.tarifas],
        )

    @staticmethod
    def toResponseDTO(ruta: RutaEntity) -> RutaSalidaDTO:
        if ruta._id is None:
            raise ValueError("La ruta no tiene ID")

        return RutaSalidaDTO(
            id=ruta._id,
            nombre=ruta.nombre,
            modalidad=ruta.modalidad,
            descripcion=ruta.descripcion,
            estado=ruta.estado,
            distancia_km=ruta.distancia_km,
            horarios=HorariosResumenMapper.toResponseDTOList(ruta.horarios),
            trayectos=TrayectosResumenMapper.toResponseDTOList(ruta.trayectos),
            tarifas=TarifaMapper.toResponseDTOList(ruta.tarifas),
        )

    @staticmethod
    def toResponseDTOList(rutas: list[RutaEntity]) -> list[RutaSalidaDTO]:
        return [RutaMapper.toResponseDTO(ruta) for ruta in rutas]
