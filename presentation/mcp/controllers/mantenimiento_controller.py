from fastmcp.exceptions import ToolError

from business.mantenimiento_service import MantenimientoService
from models.dto.mantenimiento.mantenimiento_entrada_dto import MantenimientoEntradaDTO
from models.dto.mantenimiento.mantenimiento_salida_dto import MantenimientoSalidaDTO
from models.dto.mantenimiento.mantenimiento_update_dto import MantenimientoUpdateDTO
from models.dto.eliminacion_salida_dto import EliminacionSalidaDTO
from models.dto.tipos_dto import BsonInt, Limit, Offset

from ..errors import manejar_errores_mcp
from ..orchestrator import mcp, consulta_dinamica_service
from models.dto.consulta_dinamica_entrada_dto import ConsultaDinamicaEntradaDTO
from models.dto.consulta_dinamica_salida_dto import ConsultaDinamicaSalidaDTO


@mcp.tool(annotations={"readOnlyHint": True, "destructiveHint": False})
@manejar_errores_mcp
def consultar_dinamicamente_mantenimiento(dto: ConsultaDinamicaEntradaDTO) -> ConsultaDinamicaSalidaDTO:
    """Consulta global en lenguaje natural mediante Gemini; maximo 100 documentos."""
    return consulta_dinamica_service.consultar(dto, herramienta="consultar_dinamicamente_mantenimiento")

mantenimiento_service = MantenimientoService()


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": False, "idempotentHint": False})
@manejar_errores_mcp
def crear_mantenimiento(dto: MantenimientoEntradaDTO) -> MantenimientoSalidaDTO:
    """Crea y devuelve MantenimientoSalidaDTO, sin recibir ID raiz.

    MantenimientoEntradaDTO requiere vehiculo_id, mecanico_id, fecha,
    tipo_mantenimiento, descripcion, costo_total, estado, proximo_mantenimiento
    y repuestos. vehiculo_id y mecanico_id referencian entidades existentes por
    ID, no objetos. repuestos contiene objetos completos con repuesto_id,
    nombre, cantidad y costo_unitario, no solo IDs.
    """
    return mantenimiento_service.crear_mantenimiento(dto)


@mcp.tool(annotations={"readOnlyHint": True})
@manejar_errores_mcp
def listar_mantenimientos(limit: Limit = 100, offset: Offset = 0) -> list[MantenimientoSalidaDTO]:
    """Devuelve list[MantenimientoSalidaDTO] paginada mediante limit y offset."""
    return mantenimiento_service.listar_mantenimientos(limit=limit, offset=offset)


@mcp.tool(annotations={"readOnlyHint": True})
@manejar_errores_mcp
def obtener_mantenimiento(mantenimiento_id: BsonInt) -> MantenimientoSalidaDTO:
    """Devuelve MantenimientoSalidaDTO por ID raiz; lanza ToolError si no existe."""
    mantenimiento = mantenimiento_service.obtener_mantenimiento(mantenimiento_id)
    if mantenimiento is None:
        raise ToolError("Mantenimiento no encontrado")
    return mantenimiento


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": True, "idempotentHint": True})
@manejar_errores_mcp
def actualizar_mantenimiento(
    mantenimiento_id: BsonInt, dto: MantenimientoUpdateDTO
) -> MantenimientoSalidaDTO:
    """Reemplaza el mantenimiento y devuelve MantenimientoSalidaDTO; no es parcial.

    MantenimientoUpdateDTO requiere vehiculo_id, mecanico_id, fecha,
    tipo_mantenimiento, descripcion, costo_total, estado, proximo_mantenimiento
    y repuestos. vehiculo_id y mecanico_id son referencias por ID, no objetos.
    repuestos reemplaza la lista completa con objetos que incluyen repuesto_id,
    nombre, cantidad y costo_unitario. El ID raiz no cambia.
    Lanza ToolError si no existe.
    """
    updated = mantenimiento_service.actualizar_mantenimiento(mantenimiento_id, dto)
    if updated is None:
        raise ToolError("Mantenimiento no encontrado")
    return updated


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": True, "idempotentHint": True})
@manejar_errores_mcp
def eliminar_mantenimiento(mantenimiento_id: BsonInt) -> EliminacionSalidaDTO:
    """Devuelve EliminacionSalidaDTO(deleted=True); lanza ToolError si no existe."""
    if not mantenimiento_service.eliminar_mantenimiento(mantenimiento_id):
        raise ToolError("Mantenimiento no encontrado")
    return EliminacionSalidaDTO(deleted=True)
