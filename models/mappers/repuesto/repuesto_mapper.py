from models.dto.repuesto.repuesto_entrada_dto import RepuestoEntradaDTO
from models.dto.repuesto.repuesto_salida_dto import RepuestoSalidaDTO
from models.entity.resumenes.repuesto_resumen import RepuestoResumen


class RepuestoMapper:
    @staticmethod
    def toEntity(dto: RepuestoEntradaDTO) -> RepuestoResumen:
        return RepuestoResumen(
            repuesto_id=dto.repuesto_id,
            nombre=dto.nombre,
            cantidad=dto.cantidad,
            costo_unitario=dto.costo_unitario,
        )

    @staticmethod
    def toResponseDTO(entity: RepuestoResumen) -> RepuestoSalidaDTO:
        return RepuestoSalidaDTO(
            repuesto_id=entity.repuesto_id,
            nombre=entity.nombre,
            cantidad=entity.cantidad,
            costo_unitario=entity.costo_unitario,
        )

    @staticmethod
    def toResponseDTOList(
        entities: list[RepuestoResumen],
    ) -> list[RepuestoSalidaDTO]:
        return [RepuestoMapper.toResponseDTO(entity) for entity in entities]
