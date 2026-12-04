from fastmcp.exceptions import ToolError

from business.conductor_service import ConductorService
from models.dto.conductor.conductor_entrada_dto import ConductorEntradaDTO
from models.dto.conductor.conductor_salida_dto import ConductorSalidaDTO
from models.dto.conductor.conductor_update_dto import ConductorUpdateDTO
from models.dto.eliminacion_salida_dto import EliminacionSalidaDTO
from models.dto.tipos_dto import BsonInt, Limit, Offset

from ..errors import manejar_errores_mcp
from ..orchestrator import mcp, consulta_dinamica_service
from models.dto.consulta_dinamica_entrada_dto import ConsultaDinamicaEntradaDTO
from models.dto.consulta_dinamica_salida_dto import ConsultaDinamicaSalidaDTO


@mcp.tool(annotations={"readOnlyHint": True, "destructiveHint": False})
@manejar_errores_mcp
def consultar_dinamicamente_conductor(dto: ConsultaDinamicaEntradaDTO) -> ConsultaDinamicaSalidaDTO:
    """Consulta global en lenguaje natural mediante Gemini; maximo 100 documentos."""
    return consulta_dinamica_service.consultar(dto, herramienta="consultar_dinamicamente_conductor")

conductor_service = ConductorService()


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": False, "idempotentHint": False})
@manejar_errores_mcp
def crear_conductor(dto: ConductorEntradaDTO) -> ConductorSalidaDTO:
    """Crea y devuelve ConductorSalidaDTO, sin recibir ID raiz.

    ConductorEntradaDTO requiere nombre, licencia, tipo_documento, documento,
    email y telefono. No incluye relaciones por ID ni componentes embebidos.
    """
    return conductor_service.crear_conductor(dto)


@mcp.tool(annotations={"readOnlyHint": True})
@manejar_errores_mcp
def listar_conductores(limit: Limit = 100, offset: Offset = 0) -> list[ConductorSalidaDTO]:
    """Devuelve list[ConductorSalidaDTO] paginada mediante limit y offset."""
    return conductor_service.listar_conductores(limit=limit, offset=offset)


@mcp.tool(annotations={"readOnlyHint": True})
@manejar_errores_mcp
def obtener_conductor(conductor_id: BsonInt) -> ConductorSalidaDTO:
    """Devuelve ConductorSalidaDTO por ID raiz; lanza ToolError si no existe."""
    conductor = conductor_service.obtener_conductor(conductor_id)
    if conductor is None:
        raise ToolError("Conductor no encontrado")
    return conductor


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": True, "idempotentHint": True})
@manejar_errores_mcp
def actualizar_conductor(conductor_id: BsonInt, dto: ConductorUpdateDTO) -> ConductorSalidaDTO:
    """Reemplaza el conductor y devuelve ConductorSalidaDTO; no es parcial.

    ConductorUpdateDTO requiere nombre, licencia, tipo_documento, documento,
    email y telefono. El ID raiz no cambia. Lanza ToolError si no existe.
    """
    updated = conductor_service.actualizar_conductor(conductor_id, dto)
    if updated is None:
        raise ToolError("Conductor no encontrado")
    return updated


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": True, "idempotentHint": True})
@manejar_errores_mcp
def eliminar_conductor(conductor_id: BsonInt) -> EliminacionSalidaDTO:
    """Devuelve EliminacionSalidaDTO(deleted=True); lanza ToolError si no existe."""
    if not conductor_service.eliminar_conductor(conductor_id):
        raise ToolError("Conductor no encontrado")
    return EliminacionSalidaDTO(deleted=True)
