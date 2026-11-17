from models.dto.tarjeta.tarjeta_resumen_dto import TarjetaResumenDTO
from models.entity.resumenes.tarjeta_resumen import TarjetaResumen
from models.entity.tarjeta_entity import TarjetaEntity


class TarjetaResumenMapper:
    @staticmethod
    def toResumen(tarjeta: TarjetaEntity) -> TarjetaResumen:
        return TarjetaResumen(
            tarjeta_id=tarjeta._id,
            tipo_usuario=tarjeta.tipo_usuario,
        )

    @staticmethod
    def toResponseDTO(resumen: TarjetaResumen) -> TarjetaResumenDTO:
        return TarjetaResumenDTO(
            tarjeta_id=resumen.tarjeta_id,
            tipo_usuario=resumen.tipo_usuario,
        )

    @staticmethod
    def toResponseDTOList(resumenes: list[TarjetaResumen]) -> list[TarjetaResumenDTO]:
        return [TarjetaResumenMapper.toResponseDTO(resumen) for resumen in resumenes]
