from fastmcp.exceptions import ToolError

from business.turno_service import TurnoService
from models.dto.turno.turno_entrada_dto import TurnoEntradaDTO
from models.dto.turno.turno_salida_dto import TurnoSalidaDTO
from models.dto.turno.turno_update_dto import TurnoUpdateDTO
from models.dto.eliminacion_salida_dto import EliminacionSalidaDTO
from models.dto.tipos_dto import BsonInt, Limit, Offset

from ..errors import manejar_errores_mcp
from ..orchestrator import mcp, consulta_dinamica_service
from models.dto.consulta_dinamica_entrada_dto import ConsultaDinamicaEntradaDTO
from models.dto.consulta_dinamica_salida_dto import ConsultaDinamicaSalidaDTO


@mcp.tool(annotations={"readOnlyHint": True, "destructiveHint": False})
@manejar_errores_mcp
def consultar_dinamicamente_turno(dto: ConsultaDinamicaEntradaDTO) -> ConsultaDinamicaSalidaDTO:
    """Consulta global en lenguaje natural mediante Gemini; maximo 100 documentos."""
    return consulta_dinamica_service.consultar(dto, herramienta="consultar_dinamicamente_turno")

turno_service = TurnoService()


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": False, "idempotentHint": False})
@manejar_errores_mcp
def crear_turno(dto: TurnoEntradaDTO) -> TurnoSalidaDTO:
    """Crea y devuelve TurnoSalidaDTO, sin recibir ID raiz.

    TurnoEntradaDTO requiere fechahorainicio, fechahorafin, tipo, conductor_id,
    vehiculo_id y ruta_id. Estos IDs referencian conductor, vehiculo y ruta
    existentes; no recibe objetos anidados de esas entidades.
    """
    return turno_service.crear_turno(dto)


@mcp.tool(annotations={"readOnlyHint": True})
@manejar_errores_mcp
def listar_turnos(limit: Limit = 100, offset: Offset = 0) -> list[TurnoSalidaDTO]:
    """Devuelve list[TurnoSalidaDTO] paginada mediante limit y offset."""
    return turno_service.listar_turnos(limit=limit, offset=offset)


@mcp.tool(annotations={"readOnlyHint": True})
@manejar_errores_mcp
def obtener_turno(turno_id: BsonInt) -> TurnoSalidaDTO:
    """Devuelve TurnoSalidaDTO por ID raiz; lanza ToolError si no existe."""
    turno = turno_service.obtener_turno(turno_id)
    if turno is None:
        raise ToolError("Turno no encontrado")
    return turno


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": True, "idempotentHint": True})
@manejar_errores_mcp
def actualizar_turno(turno_id: BsonInt, dto: TurnoUpdateDTO) -> TurnoSalidaDTO:
    """Reemplaza el turno y devuelve TurnoSalidaDTO; no es parcial.

    TurnoUpdateDTO requiere fechahorainicio, fechahorafin, tipo, conductor_id,
    vehiculo_id y ruta_id. Los IDs referencian entidades existentes, no objetos
    anidados. El ID raiz no cambia. Lanza ToolError si no existe.
    """
    updated = turno_service.actualizar_turno(turno_id, dto)
    if updated is None:
        raise ToolError("Turno no encontrado")
    return updated


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": True, "idempotentHint": True})
@manejar_errores_mcp
def eliminar_turno(turno_id: BsonInt) -> EliminacionSalidaDTO:
    """Devuelve EliminacionSalidaDTO(deleted=True); lanza ToolError si no existe."""
    if not turno_service.eliminar_turno(turno_id):
        raise ToolError("Turno no encontrado")
    return EliminacionSalidaDTO(deleted=True)
