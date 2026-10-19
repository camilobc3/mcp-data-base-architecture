from datetime import datetime

from business.recarga_service import RecargaService
from data.recarga_repository import RecargaRepository
from models.dto.recarga_dto import RecargaCreate, RecargaUpdate

from .orchestrator import mcp

recarga_service = RecargaService(repository=RecargaRepository())


@mcp.tool()
async def crear_recarga(recarga_id: int, vendedor_id: int, estacion_id: int,
                        tarjeta_id: int, fecha_hora: datetime, monto: float,
                        forma_pago: str):
    try:
        return recarga_service.crear_recarga(RecargaCreate(
            _id=recarga_id, vendedor_id=vendedor_id, estacion_id=estacion_id,
            tarjeta_id=tarjeta_id, fecha_hora=fecha_hora, monto=monto,
            forma_pago=forma_pago,
        ))
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def listar_recargas():
    try:
        return recarga_service.listar_recargas()
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def obtener_recarga(recarga_id: int):
    try:
        recarga = recarga_service.obtener_recarga(recarga_id)
        return recarga if recarga is not None else {"error": "Recarga no encontrada"}
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def actualizar_recarga(recarga_id: int, vendedor_id: int | None = None,
                             estacion_id: int | None = None,
                             tarjeta_id: int | None = None,
                             fecha_hora: datetime | None = None,
                             monto: float | None = None,
                             forma_pago: str | None = None):
    try:
        payload = {key: value for key, value in {
            "vendedor_id": vendedor_id, "estacion_id": estacion_id,
            "tarjeta_id": tarjeta_id, "fecha_hora": fecha_hora,
            "monto": monto, "forma_pago": forma_pago,
        }.items() if value is not None}
        if not payload:
            return {"error": "No se enviaron campos para actualizar"}
        updated = recarga_service.actualizar_recarga(
            recarga_id, RecargaUpdate(**payload)
        )
        return updated if updated is not None else {"error": "Recarga no encontrada"}
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def eliminar_recarga(recarga_id: int):
    try:
        if not recarga_service.eliminar_recarga(recarga_id):
            return {"error": "Recarga no encontrada"}
        return {"deleted": True}
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}
