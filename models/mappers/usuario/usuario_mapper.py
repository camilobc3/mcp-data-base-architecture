from models.dto.usuario.usuario_entrada_dto import UsuarioEntradaDTO
from models.dto.usuario.usuario_salida_dto import UsuarioSalidaDTO
from models.entity.usuario_entity import UsuarioEntity


class UsuarioMapper:
    @staticmethod
    def toEntity(dto: UsuarioEntradaDTO, *, entity_id: int) -> UsuarioEntity:
        return UsuarioEntity(
            _id=entity_id,
            tipo_documento=dto.tipo_documento,
            documento=dto.documento,
            nombre=dto.nombre,
            email=dto.email,
            telefono=dto.telefono,
            fecha_registro=dto.fecha_registro,
        )

    @staticmethod
    def toResponseDTO(usuario: UsuarioEntity) -> UsuarioSalidaDTO:
        if usuario._id is None:
            raise ValueError("ID no asignado")
        return UsuarioSalidaDTO(
            id=usuario._id,
            tipo_documento=usuario.tipo_documento,
            documento=usuario.documento,
            nombre=usuario.nombre,
            email=usuario.email,
            telefono=usuario.telefono,
            fecha_registro=usuario.fecha_registro,
        )

    @staticmethod
    def toResponseDTOList(usuarios: list[UsuarioEntity]) -> list[UsuarioSalidaDTO]:
        return [UsuarioMapper.toResponseDTO(usuario) for usuario in usuarios]
