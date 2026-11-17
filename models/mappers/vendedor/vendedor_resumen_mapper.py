from models.dto.vendedor.vendedor_resumen_dto import VendedorResumenDTO
from models.entity.resumenes.vendedor_resumen import VendedorResumen
from models.entity.vendedor_entity import VendedorEntity


class VendedorResumenMapper:
    @staticmethod
    def toResumen(vendedor: VendedorEntity) -> VendedorResumen:
        return VendedorResumen(
            vendedor_id=vendedor._id,
            nombre=vendedor.nombre,
        )

    @staticmethod
    def toResponseDTO(resumen: VendedorResumen) -> VendedorResumenDTO:
        return VendedorResumenDTO(
            vendedor_id=resumen.vendedor_id,
            nombre=resumen.nombre,
        )

    @staticmethod
    def toResponseDTOList(resumenes: list[VendedorResumen]) -> list[VendedorResumenDTO]:
        return [VendedorResumenMapper.toResponseDTO(resumen) for resumen in resumenes]
