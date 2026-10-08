from business.user_service import UserService
from data.user_repository import UserRepository
from models.dto.user_dto import UserCreate, UserUpdate

from .tools import mcp


user_service = UserService(repository=UserRepository())


@mcp.tool()
async def create_user(
    user_id: int,
    tipo_documento: str,
    documento: str,
    nombre: str,
    email: str,
    telefono: str,
    fecha_registro: str,
):
    """Create a user in the MongoDB users collection."""
    try:
        user = UserCreate(
            _id=user_id,
            tipo_documento=tipo_documento,
            documento=documento,
            nombre=nombre,
            email=email,
            telefono=telefono,
            fecha_registro=fecha_registro,
        )
        return user_service.create_user(user)
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def list_users():
    """Retrieve all users stored in MongoDB."""
    try:
        return user_service.list_users()
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def get_user(user_id: int):
    """Retrieve a user by its identifier."""
    try:
        user = user_service.get_user(user_id)
        return user if user is not None else {"error": "Usuario no encontrado"}
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def update_user(
    user_id: int,
    tipo_documento: str | None = None,
    documento: str | None = None,
    nombre: str | None = None,
    email: str | None = None,
    telefono: str | None = None,
    fecha_registro: str | None = None,
):
    """Update an existing user with the fields provided."""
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

        updated = user_service.update_user(user_id, UserUpdate(**payload))
        return updated if updated is not None else {"error": "Usuario no encontrado"}
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def delete_user(user_id: int):
    """Delete a user by its identifier."""
    try:
        if not user_service.delete_user(user_id):
            return {"error": "Usuario no encontrado"}
        return {"deleted": True}
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def query_users(query: str):
    """Execute a JSON MongoDB filter against the users collection."""
    try:
        return user_service.query_users(query)
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}
