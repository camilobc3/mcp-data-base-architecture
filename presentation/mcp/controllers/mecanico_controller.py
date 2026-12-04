from fastmcp.exceptions import ToolError

from business.mecanico_service import MecanicoService
from models.dto.mecanico.mecanico_entrada_dto import MecanicoEntradaDTO
from models.dto.mecanico.mecanico_salida_dto import MecanicoSalidaDTO
from models.dto.mecanico.mecanico_update_dto import MecanicoUpdateDTO
from models.dto.eliminacion_salida_dto import EliminacionSalidaDTO
from models.dto.tipos_dto import BsonInt, Limit, Offset

from ..errors import manejar_errores_mcp
from ..orchestrator import mcp, consulta_dinamica_service
from models.dto.consulta_dinamica_entrada_dto import ConsultaDinamicaEntradaDTO
from models.dto.consulta_dinamica_salida_dto import ConsultaDinamicaSalidaDTO


@mcp.tool(annotations={"readOnlyHint": True, "destructiveHint": False})
@manejar_errores_mcp
def consultar_dinamicamente_mecanico(dto: ConsultaDinamicaEntradaDTO) -> ConsultaDinamicaSalidaDTO:
    """Consulta global en lenguaje natural mediante Gemini; maximo 100 documentos."""
    return consulta_dinamica_service.consultar(dto, herramienta="consultar_dinamicamente_mecanico")

mecanico_service = MecanicoService()


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": False, "idempotentHint": False})
@manejar_errores_mcp
def crear_mecanico(dto: MecanicoEntradaDTO) -> MecanicoSalidaDTO:
    """Crea y devuelve MecanicoSalidaDTO, sin recibir ID raiz.

    MecanicoEntradaDTO requiere nombre, especialidad, tipo_documento,
    documento, email y telefono. No incluye relaciones ni componentes embebidos.
    """
    return mecanico_service.crear_mecanico(dto)


@mcp.tool(annotations={"readOnlyHint": True})
@manejar_errores_mcp
def listar_mecanicos(limit: Limit = 100, offset: Offset = 0) -> list[MecanicoSalidaDTO]:
    """Devuelve list[MecanicoSalidaDTO] paginada mediante limit y offset."""
    return mecanico_service.listar_mecanicos(limit=limit, offset=offset)


@mcp.tool(annotations={"readOnlyHint": True})
@manejar_errores_mcp
def obtener_mecanico(mecanico_id: BsonInt) -> MecanicoSalidaDTO:
    """Devuelve MecanicoSalidaDTO por ID raiz; lanza ToolError si no existe."""
    mecanico = mecanico_service.obtener_mecanico(mecanico_id)
    if mecanico is None:
        raise ToolError("Mecánico no encontrado")
    return mecanico


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": True, "idempotentHint": True})
@manejar_errores_mcp
def actualizar_mecanico(mecanico_id: BsonInt, dto: MecanicoUpdateDTO) -> MecanicoSalidaDTO:
    """Reemplaza el mecanico y devuelve MecanicoSalidaDTO; no es parcial.

    MecanicoUpdateDTO requiere nombre, especialidad, tipo_documento, documento,
    email y telefono. El ID raiz no cambia. Lanza ToolError si no existe.
    """
    updated = mecanico_service.actualizar_mecanico(mecanico_id, dto)
    if updated is None:
        raise ToolError("Mecánico no encontrado")
    return updated


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": True, "idempotentHint": True})
@manejar_errores_mcp
def eliminar_mecanico(mecanico_id: BsonInt) -> EliminacionSalidaDTO:
    """Devuelve EliminacionSalidaDTO(deleted=True); lanza ToolError si no existe."""
    if not mecanico_service.eliminar_mecanico(mecanico_id):
        raise ToolError("Mecánico no encontrado")
    return EliminacionSalidaDTO(deleted=True)
