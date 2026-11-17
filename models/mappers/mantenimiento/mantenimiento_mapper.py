from models.dto.mantenimiento.mantenimiento_entrada_dto import MantenimientoEntradaDTO
from models.dto.mantenimiento.mantenimiento_salida_dto import MantenimientoSalidaDTO
from models.entity.mantenimiento_entity import MantenimientoEntity
from models.entity.mecanico_entity import MecanicoEntity
from models.entity.vehiculo_entity import VehiculoEntity
from models.mappers.mecanico.mecanico_resumen_mapper import MecanicoResumenMapper
from models.mappers.repuesto.repuesto_mapper import RepuestoMapper
from models.mappers.repuesto.repuesto_resumen_mapper import RepuestoResumenMapper
from models.mappers.vehiculo.vehiculo_resumen_mapper import VehiculoResumenMapper


class MantenimientoMapper:
    @staticmethod
    def toEntity(
        dto: MantenimientoEntradaDTO,
        *,
        entity_id: int,
        vehiculo: VehiculoEntity,
        mecanico: MecanicoEntity,
        placa_o_identificador: str,
    ) -> MantenimientoEntity:
        return MantenimientoEntity(
            _id=entity_id,
            vehiculo=VehiculoResumenMapper.toResumen(
                vehiculo, placa_o_identificador=placa_o_identificador
            ),
            mecanico=MecanicoResumenMapper.toResumen(mecanico),
            fecha=dto.fecha,
            tipo_mantenimiento=dto.tipo_mantenimiento,
            descripcion=dto.descripcion,
            costo_total=dto.costo_total,
            estado=dto.estado,
            proximo_mantenimiento=dto.proximo_mantenimiento,
            repuestos=[RepuestoMapper.toEntity(repuesto) for repuesto in dto.repuestos],
        )

    @staticmethod
    def toResponseDTO(mantenimiento: MantenimientoEntity) -> MantenimientoSalidaDTO:
        if mantenimiento._id is None:
            raise ValueError("El mantenimiento no tiene ID")

        return MantenimientoSalidaDTO(
            id=mantenimiento._id,
            vehiculo=VehiculoResumenMapper.toResponseDTO(mantenimiento.vehiculo),
            mecanico=MecanicoResumenMapper.toResponseDTO(mantenimiento.mecanico),
            fecha=mantenimiento.fecha,
            tipo_mantenimiento=mantenimiento.tipo_mantenimiento,
            descripcion=mantenimiento.descripcion,
            costo_total=mantenimiento.costo_total,
            estado=mantenimiento.estado,
            proximo_mantenimiento=mantenimiento.proximo_mantenimiento,
            repuestos=RepuestoResumenMapper.toResponseDTOList(mantenimiento.repuestos),
        )

    @staticmethod
    def toResponseDTOList(
        mantenimientos: list[MantenimientoEntity],
    ) -> list[MantenimientoSalidaDTO]:
        return [
            MantenimientoMapper.toResponseDTO(mantenimiento)
            for mantenimiento in mantenimientos
        ]
