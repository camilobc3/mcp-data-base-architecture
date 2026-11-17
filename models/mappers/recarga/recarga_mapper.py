from models.dto.recarga.recarga_entrada_dto import RecargaEntradaDTO
from models.dto.recarga.recarga_salida_dto import RecargaSalidaDTO
from models.entity.estacion_entity import EstacionEntity
from models.entity.recarga_entity import RecargaEntity
from models.entity.tarjeta_entity import TarjetaEntity
from models.entity.vendedor_entity import VendedorEntity
from models.mappers.estacion.estacion_resumen_mapper import EstacionResumenMapper
from models.mappers.tarjeta.tarjeta_resumen_mapper import TarjetaResumenMapper
from models.mappers.vendedor.vendedor_resumen_mapper import VendedorResumenMapper


class RecargaMapper:
    @staticmethod
    def toEntity(
        dto: RecargaEntradaDTO,
        *,
        entity_id: int,
        tarjeta: TarjetaEntity,
        vendedor: VendedorEntity,
        estacion: EstacionEntity,
    ) -> RecargaEntity:
        return RecargaEntity(
            _id=entity_id,
            tarjeta=TarjetaResumenMapper.toResumen(tarjeta),
            vendedor=VendedorResumenMapper.toResumen(vendedor),
            fecha_hora=dto.fecha_hora,
            monto=dto.monto,
            forma_pago=dto.forma_pago,
            estacion=EstacionResumenMapper.toResumen(estacion),
        )

    @staticmethod
    def toResponseDTO(recarga: RecargaEntity) -> RecargaSalidaDTO:
        if recarga._id is None:
            raise ValueError("La recarga no tiene ID")

        return RecargaSalidaDTO(
            id=recarga._id,
            tarjeta=TarjetaResumenMapper.toResponseDTO(recarga.tarjeta),
            vendedor=VendedorResumenMapper.toResponseDTO(recarga.vendedor),
            fecha_hora=recarga.fecha_hora,
            monto=recarga.monto,
            forma_pago=recarga.forma_pago,
            estacion=EstacionResumenMapper.toResponseDTO(recarga.estacion),
        )

    @staticmethod
    def toResponseDTOList(recargas: list[RecargaEntity]) -> list[RecargaSalidaDTO]:
        return [RecargaMapper.toResponseDTO(recarga) for recarga in recargas]
