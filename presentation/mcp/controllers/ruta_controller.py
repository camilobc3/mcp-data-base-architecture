from fastmcp.exceptions import ToolError

from business.ruta_service import RutaService
from models.dto.ruta.ruta_entrada_dto import RutaEntradaDTO
from models.dto.ruta.ruta_salida_dto import RutaSalidaDTO
from models.dto.ruta.ruta_update_dto import RutaUpdateDTO
from models.dto.eliminacion_salida_dto import EliminacionSalidaDTO
from models.dto.tipos_dto import BsonInt, Limit, Offset

from ..errors import manejar_errores_mcp
from ..orchestrator import mcp, consulta_dinamica_service
from models.dto.consulta_dinamica_entrada_dto import ConsultaDinamicaEntradaDTO
from models.dto.consulta_dinamica_salida_dto import ConsultaDinamicaSalidaDTO


@mcp.tool(annotations={"readOnlyHint": True, "destructiveHint": False})
@manejar_errores_mcp
def consultar_dinamicamente_ruta(dto: ConsultaDinamicaEntradaDTO) -> ConsultaDinamicaSalidaDTO:
    """Consulta global en lenguaje natural mediante Gemini; maximo 100 documentos."""
    return consulta_dinamica_service.consultar(dto, herramienta="consultar_dinamicamente_ruta")

ruta_service = RutaService()


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": False, "idempotentHint": False})
@manejar_errores_mcp
def crear_ruta(dto: RutaEntradaDTO) -> RutaSalidaDTO:
    """Crea y devuelve RutaSalidaDTO, sin recibir ID raiz.

    RutaEntradaDTO requiere nombre, modalidad, descripcion, estado,
    distancia_km y listas completas de horarios, trayectos y tarifas anidados.
    Cada horario incluye horario_id, tipo_dia, primer_servicio, ultimo_servicio,
    hora_pico_inicio y hora_pico_fin. Cada trayecto incluye orden, estacion_id,
    distancia_cumulada y es_terminal; estacion_id referencia una estacion
    existente por ID, no un objeto. Cada tarifa incluye tipo_usuario, valor,
    valor_integracion, vigencia_desde y vigencia_hasta.
    """
    return ruta_service.crear_ruta(dto)


@mcp.tool(annotations={"readOnlyHint": True})
@manejar_errores_mcp
def listar_rutas(limit: Limit = 100, offset: Offset = 0) -> list[RutaSalidaDTO]:
    """Devuelve list[RutaSalidaDTO] paginada mediante limit y offset."""
    return ruta_service.listar_rutas(limit=limit, offset=offset)


@mcp.tool(annotations={"readOnlyHint": True})
@manejar_errores_mcp
def obtener_ruta(ruta_id: BsonInt) -> RutaSalidaDTO:
    """Devuelve RutaSalidaDTO por ID raiz; lanza ToolError si no existe."""
    ruta = ruta_service.obtener_ruta(ruta_id)
    if ruta is None:
        raise ToolError("Ruta no encontrada")
    return ruta


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": True, "idempotentHint": True})
@manejar_errores_mcp
def actualizar_ruta(ruta_id: BsonInt, dto: RutaUpdateDTO) -> RutaSalidaDTO:
    """Reemplaza la ruta y devuelve RutaSalidaDTO; no es parcial.

    RutaUpdateDTO requiere nombre, modalidad, descripcion, estado, distancia_km,
    horarios, trayectos y tarifas. Las listas contienen objetos completos con
    los campos descritos en crear_ruta, incluido horario_id. estacion_id de
    cada trayecto referencia una estacion existente por ID, no un objeto.
    El ID raiz no cambia. Lanza ToolError si no existe.
    """
    updated = ruta_service.actualizar_ruta(ruta_id, dto)
    if updated is None:
        raise ToolError("Ruta no encontrada")
    return updated


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": True, "idempotentHint": True})
@manejar_errores_mcp
def eliminar_ruta(ruta_id: BsonInt) -> EliminacionSalidaDTO:
    """Devuelve EliminacionSalidaDTO(deleted=True); lanza ToolError si no existe."""
    if not ruta_service.eliminar_ruta(ruta_id):
        raise ToolError("Ruta no encontrada")
    return EliminacionSalidaDTO(deleted=True)
