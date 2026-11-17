from models.dto.vehiculo.vehiculo_resumen_dto import VehiculoResumenDTO
from models.entity.resumenes.vehiculo_resumen import VehiculoResumen
from models.entity.vehiculo_entity import VehiculoEntity


class VehiculoResumenMapper:
    @staticmethod
    def toResumen(
        vehiculo: VehiculoEntity, *, placa_o_identificador: str,
    ) -> VehiculoResumen:
        return VehiculoResumen(
            vehiculo_id=vehiculo._id,
            placa_o_identificador=placa_o_identificador,
            tipo_vehiculo=vehiculo.tipo_vehiculo,
        )

    @staticmethod
    def toResponseDTO(resumen: VehiculoResumen) -> VehiculoResumenDTO:
        return VehiculoResumenDTO(
            vehiculo_id=resumen.vehiculo_id,
            placa_o_identificador=resumen.placa_o_identificador,
            tipo_vehiculo=resumen.tipo_vehiculo,
        )

    @staticmethod
    def toResponseDTOList(resumenes: list[VehiculoResumen]) -> list[VehiculoResumenDTO]:
        return [VehiculoResumenMapper.toResponseDTO(resumen) for resumen in resumenes]
