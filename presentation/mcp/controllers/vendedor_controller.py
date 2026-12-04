from fastmcp.exceptions import ToolError

from business.vendedor_service import VendedorService
from models.dto.vendedor.vendedor_entrada_dto import VendedorEntradaDTO
from models.dto.vendedor.vendedor_salida_dto import VendedorSalidaDTO
from models.dto.vendedor.vendedor_update_dto import VendedorUpdateDTO
from models.dto.eliminacion_salida_dto import EliminacionSalidaDTO
from models.dto.tipos_dto import BsonInt, Limit, Offset

from ..errors import manejar_errores_mcp
from ..orchestrator import mcp, consulta_dinamica_service
from models.dto.consulta_dinamica_entrada_dto import ConsultaDinamicaEntradaDTO
from models.dto.consulta_dinamica_salida_dto import ConsultaDinamicaSalidaDTO


@mcp.tool(annotations={"readOnlyHint": True, "destructiveHint": False})
@manejar_errores_mcp
def consultar_dinamicamente_vendedor(dto: ConsultaDinamicaEntradaDTO) -> ConsultaDinamicaSalidaDTO:
    """Consulta global en lenguaje natural mediante Gemini; maximo 100 documentos."""
    return consulta_dinamica_service.consultar(dto, herramienta="consultar_dinamicamente_vendedor")

vendedor_service = VendedorService()


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": False, "idempotentHint": False})
@manejar_errores_mcp
def crear_vendedor(dto: VendedorEntradaDTO) -> VendedorSalidaDTO:
    """Crea y devuelve VendedorSalidaDTO, sin recibir ID raiz.

    VendedorEntradaDTO requiere nombre, tipo_documento, documento, email y
    telefono. No incluye relaciones por ID ni componentes embebidos.
    """
    return vendedor_service.crear_vendedor(dto)


@mcp.tool(annotations={"readOnlyHint": True})
@manejar_errores_mcp
def listar_vendedores(limit: Limit = 100, offset: Offset = 0) -> list[VendedorSalidaDTO]:
    """Devuelve list[VendedorSalidaDTO] paginada mediante limit y offset."""
    return vendedor_service.listar_vendedores(limit=limit, offset=offset)


@mcp.tool(annotations={"readOnlyHint": True})
@manejar_errores_mcp
def obtener_vendedor(vendedor_id: BsonInt) -> VendedorSalidaDTO:
    """Devuelve VendedorSalidaDTO por ID raiz; lanza ToolError si no existe."""
    vendedor = vendedor_service.obtener_vendedor(vendedor_id)
    if vendedor is None:
        raise ToolError("Vendedor no encontrado")
    return vendedor


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": True, "idempotentHint": True})
@manejar_errores_mcp
def actualizar_vendedor(vendedor_id: BsonInt, dto: VendedorUpdateDTO) -> VendedorSalidaDTO:
    """Reemplaza el vendedor y devuelve VendedorSalidaDTO; no es parcial.

    VendedorUpdateDTO requiere nombre, tipo_documento, documento, email y
    telefono. El ID raiz no cambia. Lanza ToolError si no existe.
    """
    updated = vendedor_service.actualizar_vendedor(vendedor_id, dto)
    if updated is None:
        raise ToolError("Vendedor no encontrado")
    return updated


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": True, "idempotentHint": True})
@manejar_errores_mcp
def eliminar_vendedor(vendedor_id: BsonInt) -> EliminacionSalidaDTO:
    """Devuelve EliminacionSalidaDTO(deleted=True); lanza ToolError si no existe."""
    if not vendedor_service.eliminar_vendedor(vendedor_id):
        raise ToolError("Vendedor no encontrado")
    return EliminacionSalidaDTO(deleted=True)
