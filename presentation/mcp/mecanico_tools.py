from business.mecanico_service import MecanicoService
from data.mecanico_repository import MecanicoRepository
from models.dto.mecanico_dto import MecanicoCreate, MecanicoUpdate

from .orchestrator import mcp

mecanico_service = MecanicoService(repository=MecanicoRepository())


@mcp.tool()
async def crear_mecanico(mecanico_id: int, nombre: str, especialidad: str,
                         tipo_documento: str, documento: str, email: str,
                         telefono: str):
    try:
        return mecanico_service.crear_mecanico(MecanicoCreate(
            _id=mecanico_id, nombre=nombre, especialidad=especialidad,
            tipo_documento=tipo_documento, documento=documento,
            email=email, telefono=telefono,
        ))
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def listar_mecanicos():
    try:
        return mecanico_service.listar_mecanicos()
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def obtener_mecanico(mecanico_id: int):
    try:
        mecanico = mecanico_service.obtener_mecanico(mecanico_id)
        return mecanico if mecanico is not None else {"error": "Mecánico no encontrado"}
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def actualizar_mecanico(mecanico_id: int, nombre: str | None = None,
                              especialidad: str | None = None,
                              tipo_documento: str | None = None,
                              documento: str | None = None, email: str | None = None,
                              telefono: str | None = None):
    try:
        payload = {key: value for key, value in {
            "nombre": nombre, "especialidad": especialidad,
            "tipo_documento": tipo_documento, "documento": documento,
            "email": email, "telefono": telefono,
        }.items() if value is not None}
        if not payload:
            return {"error": "No se enviaron campos para actualizar"}
        updated = mecanico_service.actualizar_mecanico(
            mecanico_id, MecanicoUpdate(**payload)
        )
        return updated if updated is not None else {"error": "Mecánico no encontrado"}
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def eliminar_mecanico(mecanico_id: int):
    try:
        if not mecanico_service.eliminar_mecanico(mecanico_id):
            return {"error": "Mecánico no encontrado"}
        return {"deleted": True}
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}
