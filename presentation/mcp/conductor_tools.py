from business.conductor_service import ConductorService
from data.conductor_repository import ConductorRepository
from models.dto.conductor_dto import ConductorCreate, ConductorUpdate

from .orchestrator import mcp

conductor_service = ConductorService(repository=ConductorRepository())


@mcp.tool()
async def crear_conductor(conductor_id: int, nombre: str, licencia: str,
                          tipo_documento: str, documento: str, email: str,
                          telefono: str):
    try:
        return conductor_service.crear_conductor(ConductorCreate(
            _id=conductor_id, nombre=nombre, licencia=licencia,
            tipo_documento=tipo_documento, documento=documento,
            email=email, telefono=telefono,
        ))
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def listar_conductores():
    try:
        return conductor_service.listar_conductores()
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def obtener_conductor(conductor_id: int):
    try:
        conductor = conductor_service.obtener_conductor(conductor_id)
        return conductor if conductor is not None else {"error": "Conductor no encontrado"}
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def actualizar_conductor(conductor_id: int, nombre: str | None = None,
                               licencia: str | None = None,
                               tipo_documento: str | None = None,
                               documento: str | None = None, email: str | None = None,
                               telefono: str | None = None):
    try:
        payload = {key: value for key, value in {
            "nombre": nombre, "licencia": licencia,
            "tipo_documento": tipo_documento, "documento": documento,
            "email": email, "telefono": telefono,
        }.items() if value is not None}
        if not payload:
            return {"error": "No se enviaron campos para actualizar"}
        updated = conductor_service.actualizar_conductor(
            conductor_id, ConductorUpdate(**payload)
        )
        return updated if updated is not None else {"error": "Conductor no encontrado"}
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def eliminar_conductor(conductor_id: int):
    try:
        if not conductor_service.eliminar_conductor(conductor_id):
            return {"error": "Conductor no encontrado"}
        return {"deleted": True}
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}
