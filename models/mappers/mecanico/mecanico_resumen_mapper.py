from models.dto.mecanico.mecanico_resumen_dto import MecanicoResumenDTO
from models.entity.mecanico_entity import MecanicoEntity
from models.entity.resumenes.mecanico_resumen import MecanicoResumen


class MecanicoResumenMapper:
    @staticmethod
    def toResumen(mecanico: MecanicoEntity) -> MecanicoResumen:
        return MecanicoResumen(
            mecanico_id=mecanico._id,
            nombre=mecanico.nombre,
            especialidad=mecanico.especialidad,
        )

    @staticmethod
    def toResponseDTO(resumen: MecanicoResumen) -> MecanicoResumenDTO:
        return MecanicoResumenDTO(
            mecanico_id=resumen.mecanico_id,
            nombre=resumen.nombre,
            especialidad=resumen.especialidad,
        )

    @staticmethod
    def toResponseDTOList(resumenes: list[MecanicoResumen]) -> list[MecanicoResumenDTO]:
        return [MecanicoResumenMapper.toResponseDTO(resumen) for resumen in resumenes]
