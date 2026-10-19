from datetime import datetime

from business.tarjeta_service import TarjetaService
from data.tarjeta_repository import TarjetaRepository
from models.dto.tarjeta_dto import TarjetaCreate, TarjetaUpdate

from .orchestrator import mcp

tarjeta_service = TarjetaService(repository=TarjetaRepository())


@mcp.tool()
async def crear_tarjeta(tarjeta_id: int, usuario_id: int, tipo_usuario: str,
                        saldo: float, fecha_emision: datetime,
                        fecha_vencimiento: datetime, estado: str):
    try:
        return tarjeta_service.crear_tarjeta(TarjetaCreate(
            _id=tarjeta_id, usuario_id=usuario_id, tipo_usuario=tipo_usuario,
            saldo=saldo, fecha_emision=fecha_emision,
            fecha_vencimiento=fecha_vencimiento, estado=estado,
        ))
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def listar_tarjetas():
    try:
        return tarjeta_service.listar_tarjetas()
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def obtener_tarjeta(tarjeta_id: int):
    try:
        tarjeta = tarjeta_service.obtener_tarjeta(tarjeta_id)
        return tarjeta if tarjeta is not None else {"error": "Tarjeta no encontrada"}
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def actualizar_tarjeta(tarjeta_id: int, saldo: float | None = None,
                             fecha_emision: datetime | None = None,
                             fecha_vencimiento: datetime | None = None,
                             estado: str | None = None):
    try:
        payload = {key: value for key, value in {
            "saldo": saldo, "fecha_emision": fecha_emision,
            "fecha_vencimiento": fecha_vencimiento, "estado": estado,
        }.items() if value is not None}
        if not payload:
            return {"error": "No se enviaron campos para actualizar"}
        updated = tarjeta_service.actualizar_tarjeta(
            tarjeta_id, TarjetaUpdate(**payload)
        )
        return updated if updated is not None else {"error": "Tarjeta no encontrada"}
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def eliminar_tarjeta(tarjeta_id: int):
    try:
        if not tarjeta_service.eliminar_tarjeta(tarjeta_id):
            return {"error": "Tarjeta no encontrada"}
        return {"deleted": True}
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}
