from models.dto.vendedor.vendedor_entrada_dto import VendedorEntradaDTO
from models.dto.vendedor.vendedor_salida_dto import VendedorSalidaDTO
from models.entity.vendedor_entity import VendedorEntity


class VendedorMapper:
    @staticmethod
    def toEntity(dto: VendedorEntradaDTO, *, entity_id: int) -> VendedorEntity:
        return VendedorEntity(
            _id=entity_id,
            nombre=dto.nombre,
            tipo_documento=dto.tipo_documento,
            documento=dto.documento,
            email=dto.email,
            telefono=dto.telefono,
        )

    @staticmethod
    def toResponseDTO(vendedor: VendedorEntity) -> VendedorSalidaDTO:
        if vendedor._id is None:
            raise ValueError("ID no asignado")
        return VendedorSalidaDTO(
            id=vendedor._id,
            nombre=vendedor.nombre,
            tipo_documento=vendedor.tipo_documento,
            documento=vendedor.documento,
            email=vendedor.email,
            telefono=vendedor.telefono,
        )

    @staticmethod
    def toResponseDTOList(vendedores: list[VendedorEntity]) -> list[VendedorSalidaDTO]:
        return [VendedorMapper.toResponseDTO(vendedor) for vendedor in vendedores]
