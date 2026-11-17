from models.dto.conductor.conductor_entrada_dto import ConductorEntradaDTO
from models.dto.conductor.conductor_salida_dto import ConductorSalidaDTO
from models.entity.conductor_entity import ConductorEntity


class ConductorMapper:
    @staticmethod
    def toEntity(dto: ConductorEntradaDTO, *, entity_id: int) -> ConductorEntity:
        return ConductorEntity(
            _id=entity_id,
            nombre=dto.nombre,
            licencia=dto.licencia,
            tipo_documento=dto.tipo_documento,
            documento=dto.documento,
            email=dto.email,
            telefono=dto.telefono,
        )

    @staticmethod
    def toResponseDTO(conductor: ConductorEntity) -> ConductorSalidaDTO:
        if conductor._id is None:
            raise ValueError("ID no asignado")
        return ConductorSalidaDTO(
            id=conductor._id,
            nombre=conductor.nombre,
            licencia=conductor.licencia,
            tipo_documento=conductor.tipo_documento,
            documento=conductor.documento,
            email=conductor.email,
            telefono=conductor.telefono,
        )

    @staticmethod
    def toResponseDTOList(
        conductores: list[ConductorEntity],
    ) -> list[ConductorSalidaDTO]:
        return [ConductorMapper.toResponseDTO(conductor) for conductor in conductores]
