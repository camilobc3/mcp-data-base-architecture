from models.dto.bus.bus_entrada_dto import BusEntradaDTO
from models.dto.bus.bus_resumen_dto import BusResumenDTO
from models.dto.cable.cable_entrada_dto import CableEntradaDTO
from models.dto.cable.cable_resumen_dto import CableResumenDTO
from models.dto.metro.metro_entrada_dto import MetroEntradaDTO
from models.dto.metro.metro_resumen_dto import MetroResumenDTO
from models.dto.vehiculo.vehiculo_entrada_dto import VehiculoEntradaDTO
from models.dto.vehiculo.vehiculo_salida_dto import VehiculoSalidaDTO
from models.entity.resumenes.bus_resumen import BusResumen
from models.entity.resumenes.cable_resumen import CableResumen
from models.entity.resumenes.metro_resumen import MetroResumen
from models.entity.vehiculo_entity import VehiculoEntity
from models.mappers.bus.bus_mapper import BusMapper
from models.mappers.bus.bus_resumen_mapper import BusResumenMapper
from models.mappers.cable.cable_mapper import CableMapper
from models.mappers.cable.cable_resumen_mapper import CableResumenMapper
from models.mappers.metro.metro_mapper import MetroMapper
from models.mappers.metro.metro_resumen_mapper import MetroResumenMapper


class VehiculoMapper:
    @staticmethod
    def toEntity(dto: VehiculoEntradaDTO, *, entity_id: int) -> VehiculoEntity:
        detalles: BusResumen | CableResumen | MetroResumen
        if isinstance(dto.detalles_especificos, BusEntradaDTO):
            detalles = BusMapper.toEntity(dto.detalles_especificos)
        elif isinstance(dto.detalles_especificos, CableEntradaDTO):
            detalles = CableMapper.toEntity(dto.detalles_especificos)
        elif isinstance(dto.detalles_especificos, MetroEntradaDTO):
            detalles = MetroMapper.toEntity(dto.detalles_especificos)
        else:
            raise TypeError("Tipo de detalles de vehiculo no soportado")

        return VehiculoEntity(
            _id=entity_id,
            placa_o_identificador=dto.placa_o_identificador,
            modelo=dto.modelo,
            marca=dto.marca,
            a_fabricacion=dto.a_fabricacion,
            capacidad_max=dto.capacidad_max,
            estado=dto.estado,
            tipo_vehiculo=dto.tipo_vehiculo,
            detalles_especificos=detalles,
        )

    @staticmethod
    def toResponseDTO(vehiculo: VehiculoEntity) -> VehiculoSalidaDTO:
        if vehiculo._id is None:
            raise ValueError("El vehiculo no tiene ID")

        detalles: BusResumenDTO | CableResumenDTO | MetroResumenDTO
        if isinstance(vehiculo.detalles_especificos, BusResumen):
            detalles = BusResumenMapper.toResponseDTO(vehiculo.detalles_especificos)
        elif isinstance(vehiculo.detalles_especificos, CableResumen):
            detalles = CableResumenMapper.toResponseDTO(vehiculo.detalles_especificos)
        elif isinstance(vehiculo.detalles_especificos, MetroResumen):
            detalles = MetroResumenMapper.toResponseDTO(vehiculo.detalles_especificos)
        else:
            raise TypeError("Tipo de detalles de vehiculo no soportado")

        return VehiculoSalidaDTO(
            id=vehiculo._id,
            placa_o_identificador=vehiculo.placa_o_identificador,
            modelo=vehiculo.modelo,
            marca=vehiculo.marca,
            a_fabricacion=vehiculo.a_fabricacion,
            capacidad_max=vehiculo.capacidad_max,
            estado=vehiculo.estado,
            tipo_vehiculo=vehiculo.tipo_vehiculo,
            detalles_especificos=detalles,
        )

    @staticmethod
    def toResponseDTOList(vehiculos: list[VehiculoEntity]) -> list[VehiculoSalidaDTO]:
        return [VehiculoMapper.toResponseDTO(vehiculo) for vehiculo in vehiculos]
