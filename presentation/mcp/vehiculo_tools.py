from business.vehiculo_service import VehiculoService
from data.vehiculo_repository import VehiculoRepository
from models.dto.vehiculo_dto import VehiculoCreate, VehiculoUpdate

from .orchestrator import mcp

vehiculo_service = VehiculoService(repository=VehiculoRepository())


@mcp.tool()
async def crear_vehiculo(vehiculo_id: int, modelo: str, marca: str,
                         a_fabricacion: int, capacidad_max: int, estado: str,
                         tipo_vehiculo: str, detalles_especificos: dict):
    try:
        return vehiculo_service.crear_vehiculo(VehiculoCreate(
            _id=vehiculo_id, modelo=modelo, marca=marca,
            a_fabricacion=a_fabricacion, capacidad_max=capacidad_max,
            estado=estado, tipo_vehiculo=tipo_vehiculo,
            detalles_especificos=detalles_especificos,
        ))
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def listar_vehiculos():
    try:
        return vehiculo_service.listar_vehiculos()
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def obtener_vehiculo(vehiculo_id: int):
    try:
        vehiculo = vehiculo_service.obtener_vehiculo(vehiculo_id)
        return vehiculo if vehiculo is not None else {"error": "Vehículo no encontrado"}
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def actualizar_vehiculo(vehiculo_id: int, modelo: str | None = None,
                              marca: str | None = None,
                              a_fabricacion: int | None = None,
                              capacidad_max: int | None = None,
                              estado: str | None = None,
                              tipo_vehiculo: str | None = None,
                              detalles_especificos: dict | None = None):
    try:
        payload = {key: value for key, value in {
            "modelo": modelo, "marca": marca, "a_fabricacion": a_fabricacion,
            "capacidad_max": capacidad_max, "estado": estado,
            "tipo_vehiculo": tipo_vehiculo,
            "detalles_especificos": detalles_especificos,
        }.items() if value is not None}
        if not payload:
            return {"error": "No se enviaron campos para actualizar"}
        updated = vehiculo_service.actualizar_vehiculo(
            vehiculo_id, VehiculoUpdate(**payload)
        )
        return updated if updated is not None else {"error": "Vehículo no encontrado"}
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def eliminar_vehiculo(vehiculo_id: int):
    try:
        if not vehiculo_service.eliminar_vehiculo(vehiculo_id):
            return {"error": "Vehículo no encontrado"}
        return {"deleted": True}
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}
