from fastmcp.exceptions import ToolError

from business.estacion_service import EstacionService
from models.dto.estacion.estacion_entrada_dto import EstacionEntradaDTO
from models.dto.estacion.estacion_salida_dto import EstacionSalidaDTO
from models.dto.estacion.estacion_update_dto import EstacionUpdateDTO
from models.dto.eliminacion_salida_dto import EliminacionSalidaDTO
from models.dto.tipos_dto import BsonInt, Limit, Offset

from ..errors import manejar_errores_mcp
from ..orchestrator import mcp, consulta_dinamica_service
from models.dto.consulta_dinamica_entrada_dto import ConsultaDinamicaEntradaDTO
from models.dto.consulta_dinamica_salida_dto import ConsultaDinamicaSalidaDTO


@mcp.tool(annotations={"readOnlyHint": True, "destructiveHint": False})
@manejar_errores_mcp
def consultar_dinamicamente_estacion(dto: ConsultaDinamicaEntradaDTO) -> ConsultaDinamicaSalidaDTO:
    """Consulta global en lenguaje natural mediante Gemini; maximo 100 documentos."""
    return consulta_dinamica_service.consultar(dto, herramienta="consultar_dinamicamente_estacion")

estacion_service = EstacionService()


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": False, "idempotentHint": False})
@manejar_errores_mcp
def crear_estacion(dto: EstacionEntradaDTO) -> EstacionSalidaDTO:
    """Crea y devuelve EstacionSalidaDTO, sin recibir ID raiz.

    EstacionEntradaDTO requiere nombre, direccion, ubicacion,
    tiene_accesibilidad, estado y torniquetes. ubicacion es UbicacionEntradaDTO
    completo (latitud, longitud). torniquetes contiene TorniqueteEntradaDTO
    completos (torniquete_id, marca, estado), no IDs de relaciones.
    Son componentes embebidos; torniquete_id es local a la estacion.
    """
    return estacion_service.crear_estacion(dto)


@mcp.tool(annotations={"readOnlyHint": True})
@manejar_errores_mcp
def listar_estaciones(limit: Limit = 100, offset: Offset = 0) -> list[EstacionSalidaDTO]:
    """Devuelve list[EstacionSalidaDTO] paginada mediante limit y offset."""
    return estacion_service.listar_estaciones(limit=limit, offset=offset)


@mcp.tool(annotations={"readOnlyHint": True})
@manejar_errores_mcp
def obtener_estacion(estacion_id: BsonInt) -> EstacionSalidaDTO:
    """Devuelve EstacionSalidaDTO por ID raiz; lanza ToolError si no existe."""
    estacion = estacion_service.obtener_estacion(estacion_id)
    if estacion is None:
        raise ToolError("Estación no encontrada")
    return estacion


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": True, "idempotentHint": True})
@manejar_errores_mcp
def actualizar_estacion(estacion_id: BsonInt, dto: EstacionUpdateDTO) -> EstacionSalidaDTO:
    """Reemplaza la estacion y devuelve EstacionSalidaDTO; no es parcial.

    EstacionUpdateDTO requiere nombre, direccion, ubicacion,
    tiene_accesibilidad, estado y torniquetes. Incluye ubicacion completa
    (latitud, longitud) y torniquetes completos (torniquete_id, marca, estado)
    como componentes embebidos, no IDs de relaciones. El ID raiz no cambia.
    Lanza ToolError si no existe.
    """
    updated = estacion_service.actualizar_estacion(estacion_id, dto)
    if updated is None:
        raise ToolError("Estación no encontrada")
    return updated


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": True, "idempotentHint": True})
@manejar_errores_mcp
def eliminar_estacion(estacion_id: BsonInt) -> EliminacionSalidaDTO:
    """Devuelve EliminacionSalidaDTO(deleted=True); lanza ToolError si no existe."""
    if not estacion_service.eliminar_estacion(estacion_id):
        raise ToolError("Estación no encontrada")
    return EliminacionSalidaDTO(deleted=True)
