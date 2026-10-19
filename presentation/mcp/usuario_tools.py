from business.usuario_service import UsuarioService
from data.usuario_repository import UsuarioRepository
from models.dto.usuario_dto import UsuarioCreate, UsuarioUpdate

from .orchestrator import mcp


usuario_service = UsuarioService(repository=UsuarioRepository())


@mcp.tool()
async def crear_usuario(
    usuario_id: int,
    tipo_documento: str,
    documento: str,
    nombre: str,
    email: str,
    telefono: str,
    fecha_registro: str,
):
    """Crea un usuario en la colección de MongoDB."""
    try:
        usuario = UsuarioCreate(
            _id=usuario_id,
            tipo_documento=tipo_documento,
            documento=documento,
            nombre=nombre,
            email=email,
            telefono=telefono,
            fecha_registro=fecha_registro,
        )
        return usuario_service.crear_usuario(usuario)
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def listar_usuarios():
    """Obtiene todos los usuarios almacenados en MongoDB."""
    try:
        return usuario_service.listar_usuarios()
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def obtener_usuario(usuario_id: int):
    """Obtiene un usuario por su identificador."""
    try:
        usuario = usuario_service.obtener_usuario(usuario_id)
        return usuario if usuario is not None else {"error": "Usuario no encontrado"}
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def actualizar_usuario(
    usuario_id: int,
    tipo_documento: str | None = None,
    documento: str | None = None,
    nombre: str | None = None,
    email: str | None = None,
    telefono: str | None = None,
    fecha_registro: str | None = None,
):
    """Actualiza un usuario con los campos proporcionados."""
    try:
        payload = {
            key: value
            for key, value in {
                "tipo_documento": tipo_documento,
                "documento": documento,
                "nombre": nombre,
                "email": email,
                "telefono": telefono,
                "fecha_registro": fecha_registro,
            }.items()
            if value is not None
        }
        if not payload:
            return {"error": "No se enviaron campos para actualizar"}

        updated = usuario_service.actualizar_usuario(usuario_id, UsuarioUpdate(**payload))
        return updated if updated is not None else {"error": "Usuario no encontrado"}
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def eliminar_usuario(usuario_id: int):
    """Elimina un usuario por su identificador."""
    try:
        if not usuario_service.eliminar_usuario(usuario_id):
            return {"error": "Usuario no encontrado"}
        return {"deleted": True}
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def consultar_usuarios(query: str):
    """Ejecuta un filtro JSON de MongoDB sobre la colección de usuarios."""
    try:
        return usuario_service.consultar_usuarios(query)
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}
