from business.estacion_service import EstacionService
from data.estacion_repository import EstacionRepository
from models.dto.estacion_dto import EstacionCreate, EstacionUpdate

from .orchestrator import mcp

estacion_service = EstacionService(repository=EstacionRepository())


@mcp.tool()
async def crear_estacion(estacion_id: str, nombre: str, direccion: str,
                         ubicacion: dict, tiene_accesibilidad: bool,
                         estado: str, torniquetes: list[dict]):
    try:
        return estacion_service.crear_estacion(EstacionCreate(
            _id=estacion_id, nombre=nombre, direccion=direccion,
            ubicacion=ubicacion, tiene_accesibilidad=tiene_accesibilidad,
            estado=estado, torniquetes=torniquetes,
        ))
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def listar_estaciones():
    try:
        return estacion_service.listar_estaciones()
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def obtener_estacion(estacion_id: str):
    try:
        estacion = estacion_service.obtener_estacion(estacion_id)
        return estacion if estacion is not None else {"error": "Estación no encontrada"}
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def actualizar_estacion(estacion_id: str, nombre: str | None = None,
                              direccion: str | None = None,
                              ubicacion: dict | None = None,
                              tiene_accesibilidad: bool | None = None,
                              estado: str | None = None,
                              torniquetes: list[dict] | None = None):
    try:
        payload = {key: value for key, value in {
            "nombre": nombre, "direccion": direccion, "ubicacion": ubicacion,
            "tiene_accesibilidad": tiene_accesibilidad, "estado": estado,
            "torniquetes": torniquetes,
        }.items() if value is not None}
        if not payload:
            return {"error": "No se enviaron campos para actualizar"}
        updated = estacion_service.actualizar_estacion(
            estacion_id, EstacionUpdate(**payload)
        )
        return updated if updated is not None else {"error": "Estación no encontrada"}
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def eliminar_estacion(estacion_id: str):
    try:
        if not estacion_service.eliminar_estacion(estacion_id):
            return {"error": "Estación no encontrada"}
        return {"deleted": True}
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}
