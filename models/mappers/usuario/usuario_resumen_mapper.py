from models.dto.usuario.usuario_resumen_dto import UsuarioResumenDTO
from models.entity.resumenes.usuario_resumen import UsuarioResumen
from models.entity.usuario_entity import UsuarioEntity


class UsuarioResumenMapper:
    @staticmethod
    def toResumen(usuario: UsuarioEntity) -> UsuarioResumen:
        return UsuarioResumen(
            usuario_id=usuario._id,
            nombre=usuario.nombre,
        )

    @staticmethod
    def toResponseDTO(resumen: UsuarioResumen) -> UsuarioResumenDTO:
        return UsuarioResumenDTO(
            usuario_id=resumen.usuario_id,
            nombre=resumen.nombre,
        )

    @staticmethod
    def toResponseDTOList(resumenes: list[UsuarioResumen]) -> list[UsuarioResumenDTO]:
        return [UsuarioResumenMapper.toResponseDTO(resumen) for resumen in resumenes]
