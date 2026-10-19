from datetime import datetime

from business.uso_tarjeta_service import UsoTarjetaService
from data.uso_tarjeta_repository import UsoTarjetaRepository
from models.dto.uso_tarjeta_dto import UsoTarjetaCreate, UsoTarjetaUpdate

from .orchestrator import mcp

uso_tarjeta_service = UsoTarjetaService(repository=UsoTarjetaRepository())


@mcp.tool()
async def crear_uso_tarjeta(uso_id: int, tarjeta_id: int, fecha_hora: datetime,
                            monto_descontado: float, saldo_resultante: float,
                            torniquete: dict):
    try:
        return uso_tarjeta_service.crear_uso_tarjeta(UsoTarjetaCreate(
            _id=uso_id, tarjeta_id=tarjeta_id, fecha_hora=fecha_hora,
            monto_descontado=monto_descontado, saldo_resultante=saldo_resultante,
            torniquete=torniquete,
        ))
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def listar_usos_tarjeta():
    try:
        return uso_tarjeta_service.listar_usos_tarjeta()
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def obtener_uso_tarjeta(uso_id: int):
    try:
        uso = uso_tarjeta_service.obtener_uso_tarjeta(uso_id)
        return uso if uso is not None else {"error": "Uso de tarjeta no encontrado"}
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def actualizar_uso_tarjeta(uso_id: int, fecha_hora: datetime | None = None,
                                 monto_descontado: float | None = None,
                                 saldo_resultante: float | None = None,
                                 torniquete: dict | None = None):
    try:
        payload = {key: value for key, value in {
            "fecha_hora": fecha_hora, "monto_descontado": monto_descontado,
            "saldo_resultante": saldo_resultante, "torniquete": torniquete,
        }.items() if value is not None}
        if not payload:
            return {"error": "No se enviaron campos para actualizar"}
        updated = uso_tarjeta_service.actualizar_uso_tarjeta(
            uso_id, UsoTarjetaUpdate(**payload)
        )
        return updated if updated is not None else {"error": "Uso de tarjeta no encontrado"}
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def eliminar_uso_tarjeta(uso_id: int):
    try:
        if not uso_tarjeta_service.eliminar_uso_tarjeta(uso_id):
            return {"error": "Uso de tarjeta no encontrado"}
        return {"deleted": True}
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}
