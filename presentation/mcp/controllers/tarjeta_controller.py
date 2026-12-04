from fastmcp.exceptions import ToolError

from business.tarjeta_service import TarjetaService
from models.dto.tarjeta.tarjeta_entrada_dto import TarjetaEntradaDTO
from models.dto.tarjeta.tarjeta_salida_dto import TarjetaSalidaDTO
from models.dto.tarjeta.tarjeta_update_dto import TarjetaUpdateDTO
from models.dto.eliminacion_salida_dto import EliminacionSalidaDTO
from models.dto.tipos_dto import BsonInt, Limit, Offset

from ..errors import manejar_errores_mcp
from ..orchestrator import mcp, consulta_dinamica_service
from models.dto.consulta_dinamica_entrada_dto import ConsultaDinamicaEntradaDTO
from models.dto.consulta_dinamica_salida_dto import ConsultaDinamicaSalidaDTO


@mcp.tool(annotations={"readOnlyHint": True, "destructiveHint": False})
@manejar_errores_mcp
def consultar_dinamicamente_tarjeta(dto: ConsultaDinamicaEntradaDTO) -> ConsultaDinamicaSalidaDTO:
    """Consulta global en lenguaje natural mediante Gemini; maximo 100 documentos."""
    return consulta_dinamica_service.consultar(dto, herramienta="consultar_dinamicamente_tarjeta")

tarjeta_service = TarjetaService()


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": False, "idempotentHint": False})
@manejar_errores_mcp
def crear_tarjeta(dto: TarjetaEntradaDTO) -> TarjetaSalidaDTO:
    """Crea y devuelve TarjetaSalidaDTO, sin recibir ID raiz.

    TarjetaEntradaDTO requiere usuario_id, tipo_usuario, saldo, fecha_emision,
    fecha_vencimiento y estado. usuario_id referencia un usuario existente
    por ID; no recibe un objeto usuario anidado ni crea el usuario.
    """
    return tarjeta_service.crear_tarjeta(dto)


@mcp.tool(annotations={"readOnlyHint": True})
@manejar_errores_mcp
def listar_tarjetas(limit: Limit = 100, offset: Offset = 0) -> list[TarjetaSalidaDTO]:
    """Devuelve list[TarjetaSalidaDTO] paginada mediante limit y offset."""
    return tarjeta_service.listar_tarjetas(limit=limit, offset=offset)


@mcp.tool(annotations={"readOnlyHint": True})
@manejar_errores_mcp
def obtener_tarjeta(tarjeta_id: BsonInt) -> TarjetaSalidaDTO:
    """Devuelve TarjetaSalidaDTO por ID raiz; lanza ToolError si no existe."""
    tarjeta = tarjeta_service.obtener_tarjeta(tarjeta_id)
    if tarjeta is None:
        raise ToolError("Tarjeta no encontrada")
    return tarjeta


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": True, "idempotentHint": True})
@manejar_errores_mcp
def actualizar_tarjeta(tarjeta_id: BsonInt, dto: TarjetaUpdateDTO) -> TarjetaSalidaDTO:
    """Reemplaza la tarjeta y devuelve TarjetaSalidaDTO; no es parcial.

    TarjetaUpdateDTO requiere usuario_id, tipo_usuario, saldo, fecha_emision,
    fecha_vencimiento y estado. usuario_id referencia un usuario existente
    por ID, no un objeto. El ID raiz no cambia. Lanza ToolError si no existe.
    """
    updated = tarjeta_service.actualizar_tarjeta(tarjeta_id, dto)
    if updated is None:
        raise ToolError("Tarjeta no encontrada")
    return updated


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": True, "idempotentHint": True})
@manejar_errores_mcp
def eliminar_tarjeta(tarjeta_id: BsonInt) -> EliminacionSalidaDTO:
    """Devuelve EliminacionSalidaDTO(deleted=True); lanza ToolError si no existe."""
    if not tarjeta_service.eliminar_tarjeta(tarjeta_id):
        raise ToolError("Tarjeta no encontrada")
    return EliminacionSalidaDTO(deleted=True)
