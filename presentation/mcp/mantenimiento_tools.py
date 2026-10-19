from datetime import datetime

from business.mantenimiento_service import MantenimientoService
from data.mantenimiento_repository import MantenimientoRepository
from models.dto.mantenimiento_dto import MantenimientoCreate, MantenimientoUpdate

from .orchestrator import mcp

mantenimiento_service = MantenimientoService(repository=MantenimientoRepository())


@mcp.tool()
async def crear_mantenimiento(mantenimiento_id: int, mecanico_id: int,
                               vehiculo_id: int, fecha: datetime,
                               tipo_mantenimiento: str, descripcion: str,
                               costo_total: float, estado: str,
                               proximo_mantenimiento: datetime,
                               repuestos: list[dict]):
    try:
        return mantenimiento_service.crear_mantenimiento(MantenimientoCreate(
            _id=mantenimiento_id, mecanico_id=mecanico_id,
            vehiculo_id=vehiculo_id, fecha=fecha,
            tipo_mantenimiento=tipo_mantenimiento, descripcion=descripcion,
            costo_total=costo_total, estado=estado,
            proximo_mantenimiento=proximo_mantenimiento, repuestos=repuestos,
        ))
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def listar_mantenimientos():
    try:
        return mantenimiento_service.listar_mantenimientos()
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def obtener_mantenimiento(mantenimiento_id: int):
    try:
        mantenimiento = mantenimiento_service.obtener_mantenimiento(mantenimiento_id)
        return (
            mantenimiento
            if mantenimiento is not None
            else {"error": "Mantenimiento no encontrado"}
        )
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def actualizar_mantenimiento(
    mantenimiento_id: int, fecha: datetime | None = None,
    tipo_mantenimiento: str | None = None, descripcion: str | None = None,
    costo_total: float | None = None, estado: str | None = None,
    proximo_mantenimiento: datetime | None = None,
    repuestos: list[dict] | None = None
):
    try:
        payload = {key: value for key, value in {
            "fecha": fecha, "tipo_mantenimiento": tipo_mantenimiento,
            "descripcion": descripcion, "costo_total": costo_total,
            "estado": estado, "proximo_mantenimiento": proximo_mantenimiento,
            "repuestos": repuestos,
        }.items() if value is not None}
        if not payload:
            return {"error": "No se enviaron campos para actualizar"}
        updated = mantenimiento_service.actualizar_mantenimiento(
            mantenimiento_id, MantenimientoUpdate(**payload)
        )
        return (
            updated
            if updated is not None
            else {"error": "Mantenimiento no encontrado"}
        )
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def eliminar_mantenimiento(mantenimiento_id: int):
    try:
        if not mantenimiento_service.eliminar_mantenimiento(mantenimiento_id):
            return {"error": "Mantenimiento no encontrado"}
        return {"deleted": True}
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}
