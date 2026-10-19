from business.ruta_service import RutaService
from data.ruta_repository import RutaRepository
from models.dto.ruta_dto import RutaCreate, RutaUpdate

from .orchestrator import mcp

ruta_service = RutaService(repository=RutaRepository())


@mcp.tool()
async def crear_ruta(ruta_id: int, estacion_id: int, nombre: str,
                     modalidad: str, descripcion: str, estado: str,
                     distancia_km: float, horarios: list[dict],
                     trayectos: list[dict], tarifas: list[dict]):
    try:
        return ruta_service.crear_ruta(RutaCreate(
            _id=ruta_id, estacion_id=estacion_id, nombre=nombre,
            modalidad=modalidad, descripcion=descripcion, estado=estado,
            distancia_km=distancia_km, horarios=horarios,
            trayectos=trayectos, tarifas=tarifas,
        ))
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def listar_rutas():
    try:
        return ruta_service.listar_rutas()
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def obtener_ruta(ruta_id: int):
    try:
        ruta = ruta_service.obtener_ruta(ruta_id)
        return ruta if ruta is not None else {"error": "Ruta no encontrada"}
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def actualizar_ruta(ruta_id: int, estacion_id: int | None = None,
                          nombre: str | None = None,
                          modalidad: str | None = None,
                          descripcion: str | None = None,
                          estado: str | None = None,
                          distancia_km: float | None = None,
                          horarios: list[dict] | None = None,
                          trayectos: list[dict] | None = None,
                          tarifas: list[dict] | None = None):
    try:
        payload = {key: value for key, value in {
            "estacion_id": estacion_id, "nombre": nombre,
            "modalidad": modalidad, "descripcion": descripcion,
            "estado": estado, "distancia_km": distancia_km,
            "horarios": horarios, "trayectos": trayectos, "tarifas": tarifas,
        }.items() if value is not None}
        if not payload:
            return {"error": "No se enviaron campos para actualizar"}
        updated = ruta_service.actualizar_ruta(ruta_id, RutaUpdate(**payload))
        return updated if updated is not None else {"error": "Ruta no encontrada"}
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def eliminar_ruta(ruta_id: int):
    try:
        if not ruta_service.eliminar_ruta(ruta_id):
            return {"error": "Ruta no encontrada"}
        return {"deleted": True}
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}
