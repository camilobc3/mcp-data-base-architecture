from datetime import datetime

from business.turno_service import TurnoService
from data.turno_repository import TurnoRepository
from models.dto.turno_dto import TurnoCreate, TurnoUpdate

from .orchestrator import mcp

turno_service = TurnoService(repository=TurnoRepository())


@mcp.tool()
async def crear_turno(turno_id: int, conductor_id: int, ruta_id: int,
                      vehiculo_id: str, fechahorainicio: datetime,
                      fechahorafin: datetime, tipo: str):
    try:
        return turno_service.crear_turno(TurnoCreate(
            _id=turno_id, conductor_id=conductor_id, ruta_id=ruta_id,
            vehiculo_id=vehiculo_id, fechahorainicio=fechahorainicio,
            fechahorafin=fechahorafin, tipo=tipo,
        ))
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def listar_turnos():
    try:
        return turno_service.listar_turnos()
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def obtener_turno(turno_id: int):
    try:
        turno = turno_service.obtener_turno(turno_id)
        return turno if turno is not None else {"error": "Turno no encontrado"}
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def actualizar_turno(turno_id: int, conductor_id: int | None = None,
                           ruta_id: int | None = None,
                           vehiculo_id: str | None = None,
                           fechahorainicio: datetime | None = None,
                           fechahorafin: datetime | None = None,
                           tipo: str | None = None):
    try:
        payload = {key: value for key, value in {
            "conductor_id": conductor_id, "ruta_id": ruta_id,
            "vehiculo_id": vehiculo_id, "fechahorainicio": fechahorainicio,
            "fechahorafin": fechahorafin, "tipo": tipo,
        }.items() if value is not None}
        if not payload:
            return {"error": "No se enviaron campos para actualizar"}
        updated = turno_service.actualizar_turno(turno_id, TurnoUpdate(**payload))
        return updated if updated is not None else {"error": "Turno no encontrado"}
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def eliminar_turno(turno_id: int):
    try:
        if not turno_service.eliminar_turno(turno_id):
            return {"error": "Turno no encontrado"}
        return {"deleted": True}
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}
