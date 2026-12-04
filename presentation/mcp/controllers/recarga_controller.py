from fastmcp.exceptions import ToolError

from business.recarga_service import RecargaService
from models.dto.recarga.recarga_entrada_dto import RecargaEntradaDTO
from models.dto.recarga.recarga_salida_dto import RecargaSalidaDTO
from models.dto.recarga.recarga_update_dto import RecargaUpdateDTO
from models.dto.eliminacion_salida_dto import EliminacionSalidaDTO
from models.dto.tipos_dto import BsonInt, Limit, Offset

from ..errors import manejar_errores_mcp
from ..orchestrator import mcp, consulta_dinamica_service
from models.dto.consulta_dinamica_entrada_dto import ConsultaDinamicaEntradaDTO
from models.dto.consulta_dinamica_salida_dto import ConsultaDinamicaSalidaDTO


@mcp.tool(annotations={"readOnlyHint": True, "destructiveHint": False})
@manejar_errores_mcp
def consultar_dinamicamente_recarga(dto: ConsultaDinamicaEntradaDTO) -> ConsultaDinamicaSalidaDTO:
    """Consulta global en lenguaje natural mediante Gemini; maximo 100 documentos."""
    return consulta_dinamica_service.consultar(dto, herramienta="consultar_dinamicamente_recarga")

recarga_service = RecargaService()


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": False, "idempotentHint": False})
@manejar_errores_mcp
def crear_recarga(dto: RecargaEntradaDTO) -> RecargaSalidaDTO:
    """Crea y devuelve RecargaSalidaDTO, sin recibir ID raiz.

    RecargaEntradaDTO requiere tarjeta_id, vendedor_id, fecha_hora, monto,
    forma_pago y estacion_id. tarjeta_id, vendedor_id y estacion_id referencian
    entidades existentes por ID, no objetos anidados.
    """
    return recarga_service.crear_recarga(dto)


@mcp.tool(annotations={"readOnlyHint": True})
@manejar_errores_mcp
def listar_recargas(limit: Limit = 100, offset: Offset = 0) -> list[RecargaSalidaDTO]:
    """Devuelve list[RecargaSalidaDTO] paginada mediante limit y offset."""
    return recarga_service.listar_recargas(limit=limit, offset=offset)


@mcp.tool(annotations={"readOnlyHint": True})
@manejar_errores_mcp
def obtener_recarga(recarga_id: BsonInt) -> RecargaSalidaDTO:
    """Devuelve RecargaSalidaDTO por ID raiz; lanza ToolError si no existe."""
    recarga = recarga_service.obtener_recarga(recarga_id)
    if recarga is None:
        raise ToolError("Recarga no encontrada")
    return recarga


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": True, "idempotentHint": True})
@manejar_errores_mcp
def actualizar_recarga(recarga_id: BsonInt, dto: RecargaUpdateDTO) -> RecargaSalidaDTO:
    """Reemplaza la recarga y devuelve RecargaSalidaDTO; no es parcial.

    RecargaUpdateDTO requiere tarjeta_id, vendedor_id, fecha_hora, monto,
    forma_pago y estacion_id. Los IDs referencian entidades existentes, no
    objetos anidados. El ID raiz no cambia. Lanza ToolError si no existe.
    """
    updated = recarga_service.actualizar_recarga(recarga_id, dto)
    if updated is None:
        raise ToolError("Recarga no encontrada")
    return updated


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": True, "idempotentHint": True})
@manejar_errores_mcp
def eliminar_recarga(recarga_id: BsonInt) -> EliminacionSalidaDTO:
    """Devuelve EliminacionSalidaDTO(deleted=True); lanza ToolError si no existe."""
    if not recarga_service.eliminar_recarga(recarga_id):
        raise ToolError("Recarga no encontrada")
    return EliminacionSalidaDTO(deleted=True)
