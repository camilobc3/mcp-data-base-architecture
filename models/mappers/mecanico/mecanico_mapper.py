from models.dto.mecanico.mecanico_entrada_dto import MecanicoEntradaDTO
from models.dto.mecanico.mecanico_salida_dto import MecanicoSalidaDTO
from models.entity.mecanico_entity import MecanicoEntity


class MecanicoMapper:
    @staticmethod
    def toEntity(dto: MecanicoEntradaDTO, *, entity_id: int) -> MecanicoEntity:
        return MecanicoEntity(
            _id=entity_id,
            nombre=dto.nombre,
            especialidad=dto.especialidad,
            tipo_documento=dto.tipo_documento,
            documento=dto.documento,
            email=dto.email,
            telefono=dto.telefono,
        )

    @staticmethod
    def toResponseDTO(mecanico: MecanicoEntity) -> MecanicoSalidaDTO:
        if mecanico._id is None:
            raise ValueError("ID no asignado")
        return MecanicoSalidaDTO(
            id=mecanico._id,
            nombre=mecanico.nombre,
            especialidad=mecanico.especialidad,
            tipo_documento=mecanico.tipo_documento,
            documento=mecanico.documento,
            email=mecanico.email,
            telefono=mecanico.telefono,
        )

    @staticmethod
    def toResponseDTOList(mecanicos: list[MecanicoEntity]) -> list[MecanicoSalidaDTO]:
        return [MecanicoMapper.toResponseDTO(mecanico) for mecanico in mecanicos]
