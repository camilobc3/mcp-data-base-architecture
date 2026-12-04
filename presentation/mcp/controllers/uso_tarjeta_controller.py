from fastmcp.exceptions import ToolError

from business.uso_tarjeta_service import UsoTarjetaService
from models.dto.uso_tarjeta.uso_tarjeta_entrada_dto import UsoTarjetaEntradaDTO
from models.dto.uso_tarjeta.uso_tarjeta_salida_dto import UsoTarjetaSalidaDTO
from models.dto.uso_tarjeta.uso_tarjeta_update_dto import UsoTarjetaUpdateDTO
from models.dto.eliminacion_salida_dto import EliminacionSalidaDTO
from models.dto.tipos_dto import BsonInt, Limit, Offset

from ..errors import manejar_errores_mcp
from ..orchestrator import mcp, consulta_dinamica_service
from models.dto.consulta_dinamica_entrada_dto import ConsultaDinamicaEntradaDTO
from models.dto.consulta_dinamica_salida_dto import ConsultaDinamicaSalidaDTO


@mcp.tool(annotations={"readOnlyHint": True, "destructiveHint": False})
@manejar_errores_mcp
def consultar_dinamicamente_uso_tarjeta(dto: ConsultaDinamicaEntradaDTO) -> ConsultaDinamicaSalidaDTO:
    """Consulta global en lenguaje natural mediante Gemini; maximo 100 documentos."""
    return consulta_dinamica_service.consultar(dto, herramienta="consultar_dinamicamente_uso_tarjeta")

uso_tarjeta_service = UsoTarjetaService()


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": False, "idempotentHint": False})
@manejar_errores_mcp
def crear_uso_tarjeta(dto: UsoTarjetaEntradaDTO) -> UsoTarjetaSalidaDTO:
    """Crea y devuelve UsoTarjetaSalidaDTO, sin recibir ID raiz.

    UsoTarjetaEntradaDTO requiere tarjeta_id, fecha_hora, monto_descontado,
    saldo_resultante, estacion_id y torniquete_id. tarjeta_id y estacion_id
    referencian entidades existentes por ID. torniquete_id es local a la
    estacion: se identifica mediante el par estacion_id y torniquete_id.
    No recibe objetos anidados de tarjeta, estacion ni torniquete.
    """
    return uso_tarjeta_service.crear_uso_tarjeta(dto)


@mcp.tool(annotations={"readOnlyHint": True})
@manejar_errores_mcp
def listar_usos_tarjeta(limit: Limit = 100, offset: Offset = 0) -> list[UsoTarjetaSalidaDTO]:
    """Devuelve list[UsoTarjetaSalidaDTO] paginada mediante limit y offset."""
    return uso_tarjeta_service.listar_usos_tarjeta(limit=limit, offset=offset)


@mcp.tool(annotations={"readOnlyHint": True})
@manejar_errores_mcp
def obtener_uso_tarjeta(uso_id: BsonInt) -> UsoTarjetaSalidaDTO:
    """Devuelve UsoTarjetaSalidaDTO por ID raiz; lanza ToolError si no existe."""
    uso = uso_tarjeta_service.obtener_uso_tarjeta(uso_id)
    if uso is None:
        raise ToolError("Uso de tarjeta no encontrado")
    return uso


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": True, "idempotentHint": True})
@manejar_errores_mcp
def actualizar_uso_tarjeta(uso_id: BsonInt, dto: UsoTarjetaUpdateDTO) -> UsoTarjetaSalidaDTO:
    """Reemplaza el uso y devuelve UsoTarjetaSalidaDTO; no es parcial.

    UsoTarjetaUpdateDTO requiere tarjeta_id, fecha_hora, monto_descontado,
    saldo_resultante, estacion_id y torniquete_id. tarjeta_id y estacion_id
    son referencias por ID. El torniquete se identifica por estacion_id y su
    torniquete_id local, no por un objeto anidado. El ID raiz no cambia.
    Lanza ToolError si no existe.
    """
    updated = uso_tarjeta_service.actualizar_uso_tarjeta(uso_id, dto)
    if updated is None:
        raise ToolError("Uso de tarjeta no encontrado")
    return updated


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": True, "idempotentHint": True})
@manejar_errores_mcp
def eliminar_uso_tarjeta(uso_id: BsonInt) -> EliminacionSalidaDTO:
    """Devuelve EliminacionSalidaDTO(deleted=True); lanza ToolError si no existe."""
    if not uso_tarjeta_service.eliminar_uso_tarjeta(uso_id):
        raise ToolError("Uso de tarjeta no encontrado")
    return EliminacionSalidaDTO(deleted=True)
