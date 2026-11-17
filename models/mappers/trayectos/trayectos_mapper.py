from models.dto.trayectos.trayectos_entrada_dto import TrayectosEntradaDTO
from models.dto.trayectos.trayectos_salida_dto import TrayectosSalidaDTO
from models.entity.estacion_entity import EstacionEntity
from models.entity.resumenes.trayectos_resumen import TrayectosResumen


class TrayectosMapper:
    @staticmethod
    def toEntity(
        dto: TrayectosEntradaDTO, *, estacion: EstacionEntity
    ) -> TrayectosResumen:
        return TrayectosResumen(
            orden=dto.orden,
            estacion_id=dto.estacion_id,
            nombre_estacion=estacion.nombre,
            distancia_cumulada=dto.distancia_cumulada,
            es_terminal=dto.es_terminal,
        )

    @staticmethod
    def toResponseDTO(entity: TrayectosResumen) -> TrayectosSalidaDTO:
        return TrayectosSalidaDTO(
            orden=entity.orden,
            estacion_id=entity.estacion_id,
            nombre_estacion=entity.nombre_estacion,
            distancia_cumulada=entity.distancia_cumulada,
            es_terminal=entity.es_terminal,
        )

    @staticmethod
    def toResponseDTOList(
        entities: list[TrayectosResumen],
    ) -> list[TrayectosSalidaDTO]:
        return [TrayectosMapper.toResponseDTO(entity) for entity in entities]
