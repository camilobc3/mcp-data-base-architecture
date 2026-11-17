from models.dto.uso_tarjeta.uso_tarjeta_entrada_dto import UsoTarjetaEntradaDTO
from models.dto.uso_tarjeta.uso_tarjeta_salida_dto import UsoTarjetaSalidaDTO
from models.entity.embebidos.torniquete_entity import TorniqueteEntity
from models.entity.estacion_entity import EstacionEntity
from models.entity.tarjeta_entity import TarjetaEntity
from models.entity.uso_tarjeta_entity import UsoTarjetaEntity
from models.mappers.tarjeta.tarjeta_resumen_mapper import TarjetaResumenMapper
from models.mappers.torniquete.torniquete_resumen_mapper import TorniqueteResumenMapper


class UsoTarjetaMapper:
    @staticmethod
    def toEntity(
        dto: UsoTarjetaEntradaDTO,
        *,
        entity_id: int,
        tarjeta: TarjetaEntity,
        torniquete: TorniqueteEntity,
        estacion: EstacionEntity,
    ) -> UsoTarjetaEntity:
        return UsoTarjetaEntity(
            _id=entity_id,
            tarjeta=TarjetaResumenMapper.toResumen(tarjeta),
            fecha_hora=dto.fecha_hora,
            monto_descontado=dto.monto_descontado,
            saldo_resultante=dto.saldo_resultante,
            torniquete=TorniqueteResumenMapper.toResumen(torniquete, estacion=estacion),
        )

    @staticmethod
    def toResponseDTO(uso_tarjeta: UsoTarjetaEntity) -> UsoTarjetaSalidaDTO:
        if uso_tarjeta._id is None:
            raise ValueError("El uso de tarjeta no tiene ID")

        return UsoTarjetaSalidaDTO(
            id=uso_tarjeta._id,
            tarjeta=TarjetaResumenMapper.toResponseDTO(uso_tarjeta.tarjeta),
            fecha_hora=uso_tarjeta.fecha_hora,
            monto_descontado=uso_tarjeta.monto_descontado,
            saldo_resultante=uso_tarjeta.saldo_resultante,
            torniquete=TorniqueteResumenMapper.toResponseDTO(uso_tarjeta.torniquete),
        )

    @staticmethod
    def toResponseDTOList(
        usos_tarjeta: list[UsoTarjetaEntity],
    ) -> list[UsoTarjetaSalidaDTO]:
        return [UsoTarjetaMapper.toResponseDTO(uso_tarjeta) for uso_tarjeta in usos_tarjeta]
