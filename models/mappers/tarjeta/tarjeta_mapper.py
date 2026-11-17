from models.dto.tarjeta.tarjeta_entrada_dto import TarjetaEntradaDTO
from models.dto.tarjeta.tarjeta_salida_dto import TarjetaSalidaDTO
from models.entity.tarjeta_entity import TarjetaEntity
from models.entity.usuario_entity import UsuarioEntity
from models.mappers.usuario.usuario_resumen_mapper import UsuarioResumenMapper


class TarjetaMapper:
    @staticmethod
    def toEntity(
        dto: TarjetaEntradaDTO, *, entity_id: int, usuario: UsuarioEntity
    ) -> TarjetaEntity:
        return TarjetaEntity(
            _id=entity_id,
            usuario=UsuarioResumenMapper.toResumen(usuario),
            tipo_usuario=dto.tipo_usuario,
            saldo=dto.saldo,
            fecha_emision=dto.fecha_emision,
            fecha_vencimiento=dto.fecha_vencimiento,
            estado=dto.estado,
        )

    @staticmethod
    def toResponseDTO(tarjeta: TarjetaEntity) -> TarjetaSalidaDTO:
        if tarjeta._id is None:
            raise ValueError("La tarjeta no tiene ID")

        return TarjetaSalidaDTO(
            id=tarjeta._id,
            usuario=UsuarioResumenMapper.toResponseDTO(tarjeta.usuario),
            tipo_usuario=tarjeta.tipo_usuario,
            saldo=tarjeta.saldo,
            fecha_emision=tarjeta.fecha_emision,
            fecha_vencimiento=tarjeta.fecha_vencimiento,
            estado=tarjeta.estado,
        )

    @staticmethod
    def toResponseDTOList(tarjetas: list[TarjetaEntity]) -> list[TarjetaSalidaDTO]:
        return [TarjetaMapper.toResponseDTO(tarjeta) for tarjeta in tarjetas]
