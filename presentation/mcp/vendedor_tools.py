from business.vendedor_service import VendedorService
from data.vendedor_repository import VendedorRepository
from models.dto.vendedor_dto import VendedorCreate, VendedorUpdate

from .orchestrator import mcp

vendedor_service = VendedorService(repository=VendedorRepository())


@mcp.tool()
async def crear_vendedor(vendedor_id: int, nombre: str, tipo_documento: str,
                         documento: str, email: str, telefono: str):
    try:
        return vendedor_service.crear_vendedor(VendedorCreate(
            _id=vendedor_id, nombre=nombre, tipo_documento=tipo_documento,
            documento=documento, email=email, telefono=telefono,
        ))
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def listar_vendedores():
    try:
        return vendedor_service.listar_vendedores()
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def obtener_vendedor(vendedor_id: int):
    try:
        vendedor = vendedor_service.obtener_vendedor(vendedor_id)
        return vendedor if vendedor is not None else {"error": "Vendedor no encontrado"}
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def actualizar_vendedor(vendedor_id: int, nombre: str | None = None,
                              tipo_documento: str | None = None,
                              documento: str | None = None, email: str | None = None,
                              telefono: str | None = None):
    try:
        payload = {key: value for key, value in {
            "nombre": nombre, "tipo_documento": tipo_documento,
            "documento": documento, "email": email, "telefono": telefono,
        }.items() if value is not None}
        if not payload:
            return {"error": "No se enviaron campos para actualizar"}
        updated = vendedor_service.actualizar_vendedor(
            vendedor_id, VendedorUpdate(**payload)
        )
        return updated if updated is not None else {"error": "Vendedor no encontrado"}
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}


@mcp.tool()
async def eliminar_vendedor(vendedor_id: int):
    try:
        if not vendedor_service.eliminar_vendedor(vendedor_id):
            return {"error": "Vendedor no encontrado"}
        return {"deleted": True}
    except Exception as error:
        return {"error": str(error), "type": type(error).__name__}
