from models.dto.turno.turno_entrada_dto import TurnoEntradaDTO
from models.dto.turno.turno_salida_dto import TurnoSalidaDTO
from models.entity.conductor_entity import ConductorEntity
from models.entity.ruta_entity import RutaEntity
from models.entity.turno_entity import TurnoEntity
from models.entity.vehiculo_entity import VehiculoEntity
from models.mappers.conductor.conductor_resumen_mapper import ConductorResumenMapper
from models.mappers.ruta.ruta_resumen_mapper import RutaResumenMapper
from models.mappers.vehiculo.vehiculo_resumen_mapper import VehiculoResumenMapper


class TurnoMapper:
    @staticmethod
    def toEntity(
        dto: TurnoEntradaDTO,
        *,
        entity_id: int,
        conductor: ConductorEntity,
        vehiculo: VehiculoEntity,
        ruta: RutaEntity,
        placa_o_identificador: str,
    ) -> TurnoEntity:
        return TurnoEntity(
            _id=entity_id,
            fechahorainicio=dto.fechahorainicio,
            fechahorafin=dto.fechahorafin,
            tipo=dto.tipo,
            conductor=ConductorResumenMapper.toResumen(conductor),
            vehiculo=VehiculoResumenMapper.toResumen(
                vehiculo, placa_o_identificador=placa_o_identificador
            ),
            ruta=RutaResumenMapper.toResumen(ruta),
        )

    @staticmethod
    def toResponseDTO(turno: TurnoEntity) -> TurnoSalidaDTO:
        if turno._id is None:
            raise ValueError("El turno no tiene ID")

        return TurnoSalidaDTO(
            id=turno._id,
            fechahorainicio=turno.fechahorainicio,
            fechahorafin=turno.fechahorafin,
            tipo=turno.tipo,
            conductor=ConductorResumenMapper.toResponseDTO(turno.conductor),
            vehiculo=VehiculoResumenMapper.toResponseDTO(turno.vehiculo),
            ruta=RutaResumenMapper.toResponseDTO(turno.ruta),
        )

    @staticmethod
    def toResponseDTOList(turnos: list[TurnoEntity]) -> list[TurnoSalidaDTO]:
        return [TurnoMapper.toResponseDTO(turno) for turno in turnos]
