from fastmcp.exceptions import ToolError

from business.usuario_service import UsuarioService
from models.dto.usuario.usuario_entrada_dto import UsuarioEntradaDTO
from models.dto.usuario.usuario_salida_dto import UsuarioSalidaDTO
from models.dto.usuario.usuario_update_dto import UsuarioUpdateDTO
from models.dto.eliminacion_salida_dto import EliminacionSalidaDTO
from models.dto.tipos_dto import BsonInt, Limit, Offset

from ..errors import manejar_errores_mcp
from ..orchestrator import mcp, consulta_dinamica_service
from models.dto.consulta_dinamica_entrada_dto import ConsultaDinamicaEntradaDTO
from models.dto.consulta_dinamica_salida_dto import ConsultaDinamicaSalidaDTO


@mcp.tool(annotations={"readOnlyHint": True, "destructiveHint": False})
@manejar_errores_mcp
def consultar_dinamicamente_usuario(dto: ConsultaDinamicaEntradaDTO) -> ConsultaDinamicaSalidaDTO:
    """Consulta global en lenguaje natural mediante Gemini; maximo 100 documentos."""
    return consulta_dinamica_service.consultar(dto, herramienta="consultar_dinamicamente_usuario")

usuario_service = UsuarioService()


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": False, "idempotentHint": False})
@manejar_errores_mcp
def crear_usuario(dto: UsuarioEntradaDTO) -> UsuarioSalidaDTO:
    """Crea y devuelve UsuarioSalidaDTO, sin recibir ID raiz.

    UsuarioEntradaDTO requiere tipo_documento, documento, nombre, email,
    telefono y fecha_registro. No incluye relaciones ni componentes embebidos.
    """
    return usuario_service.crear_usuario(dto)


@mcp.tool(annotations={"readOnlyHint": True})
@manejar_errores_mcp
def listar_usuarios(limit: Limit = 100, offset: Offset = 0) -> list[UsuarioSalidaDTO]:
    """Devuelve list[UsuarioSalidaDTO] paginada mediante limit y offset."""
    return usuario_service.listar_usuarios(limit=limit, offset=offset)


@mcp.tool(annotations={"readOnlyHint": True})
@manejar_errores_mcp
def obtener_usuario(usuario_id: BsonInt) -> UsuarioSalidaDTO:
    """Devuelve UsuarioSalidaDTO por ID raiz; lanza ToolError si no existe."""
    usuario = usuario_service.obtener_usuario(usuario_id)
    if usuario is None:
        raise ToolError("Usuario no encontrado")
    return usuario


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": True, "idempotentHint": True})
@manejar_errores_mcp
def actualizar_usuario(usuario_id: BsonInt, dto: UsuarioUpdateDTO) -> UsuarioSalidaDTO:
    """Reemplaza el usuario y devuelve UsuarioSalidaDTO; no es parcial.

    UsuarioUpdateDTO requiere tipo_documento, documento, nombre, email,
    telefono y fecha_registro. El ID raiz no cambia. Lanza ToolError si no existe.
    """
    updated = usuario_service.actualizar_usuario(usuario_id, dto)
    if updated is None:
        raise ToolError("Usuario no encontrado")
    return updated


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": True, "idempotentHint": True})
@manejar_errores_mcp
def eliminar_usuario(usuario_id: BsonInt) -> EliminacionSalidaDTO:
    """Devuelve EliminacionSalidaDTO(deleted=True); lanza ToolError si no existe."""
    if not usuario_service.eliminar_usuario(usuario_id):
        raise ToolError("Usuario no encontrado")
    return EliminacionSalidaDTO(deleted=True)


@mcp.tool(annotations={"readOnlyHint": True})
@manejar_errores_mcp
def consultar_usuarios(query: str, limit: Limit = 100, offset: Offset = 0) -> list[UsuarioSalidaDTO]:
    """Devuelve list[UsuarioSalidaDTO] para un filtro MongoDB en una cadena JSON.

    query admite igualdad literal y los operadores $eq, $ne, $gt, $gte, $lt,
    $lte, $in, $nin, $exists, $not, $and, $or y $nor sobre campos de usuario
    permitidos. El servicio valida el filtro; no se ejecuta JSON arbitrario.
    limit y offset controlan la paginacion.
    """
    return usuario_service.consultar_usuarios(query, limit=limit, offset=offset)
