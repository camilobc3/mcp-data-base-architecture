from fastmcp.exceptions import ToolError

from business.vehiculo_service import VehiculoService
from models.dto.vehiculo.vehiculo_entrada_dto import VehiculoEntradaDTO
from models.dto.vehiculo.vehiculo_salida_dto import VehiculoSalidaDTO
from models.dto.vehiculo.vehiculo_update_dto import VehiculoUpdateDTO
from models.dto.eliminacion_salida_dto import EliminacionSalidaDTO
from models.dto.tipos_dto import BsonInt, Limit, Offset

from ..errors import manejar_errores_mcp
from ..orchestrator import mcp, consulta_dinamica_service
from models.dto.consulta_dinamica_entrada_dto import ConsultaDinamicaEntradaDTO
from models.dto.consulta_dinamica_salida_dto import ConsultaDinamicaSalidaDTO


@mcp.tool(annotations={"readOnlyHint": True, "destructiveHint": False})
@manejar_errores_mcp
def consultar_dinamicamente_vehiculo(dto: ConsultaDinamicaEntradaDTO) -> ConsultaDinamicaSalidaDTO:
    """Consulta global en lenguaje natural mediante Gemini; maximo 100 documentos."""
    return consulta_dinamica_service.consultar(dto, herramienta="consultar_dinamicamente_vehiculo")

vehiculo_service = VehiculoService()


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": False, "idempotentHint": False})
@manejar_errores_mcp
def crear_vehiculo(dto: VehiculoEntradaDTO) -> VehiculoSalidaDTO:
    """Crea y devuelve VehiculoSalidaDTO, sin recibir ID raiz.

    VehiculoEntradaDTO requiere placa_o_identificador, modelo, marca,
    a_fabricacion, capacidad_max, estado, tipo_vehiculo y detalles_especificos.
    tipo_vehiculo acepta exactamente BUS, METRO o CABLE_AEREO.
    detalles_especificos es un componente embebido completo, no un ID:
    BusEntradaDTO (placa, combustible), MetroEntradaDTO (numero_vagones,
    capacidad_vagon) o CableEntradaDTO (numero_cabina, peso_max_kg),
    correspondiente al tipo_vehiculo. No incluye relaciones por ID.
    """
    return vehiculo_service.crear_vehiculo(dto)


@mcp.tool(annotations={"readOnlyHint": True})
@manejar_errores_mcp
def listar_vehiculos(limit: Limit = 100, offset: Offset = 0) -> list[VehiculoSalidaDTO]:
    """Devuelve list[VehiculoSalidaDTO] paginada mediante limit y offset."""
    return vehiculo_service.listar_vehiculos(limit=limit, offset=offset)


@mcp.tool(annotations={"readOnlyHint": True})
@manejar_errores_mcp
def obtener_vehiculo(vehiculo_id: BsonInt) -> VehiculoSalidaDTO:
    """Devuelve VehiculoSalidaDTO por ID raiz; lanza ToolError si no existe."""
    vehiculo = vehiculo_service.obtener_vehiculo(vehiculo_id)
    if vehiculo is None:
        raise ToolError("Vehículo no encontrado")
    return vehiculo


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": True, "idempotentHint": True})
@manejar_errores_mcp
def actualizar_vehiculo(vehiculo_id: BsonInt, dto: VehiculoUpdateDTO) -> VehiculoSalidaDTO:
    """Reemplaza el vehiculo y devuelve VehiculoSalidaDTO; no es parcial.

    VehiculoUpdateDTO requiere placa_o_identificador, modelo, marca,
    a_fabricacion, capacidad_max, estado, tipo_vehiculo y detalles_especificos.
    tipo_vehiculo acepta exactamente BUS, METRO o CABLE_AEREO. Incluye el
    componente embebido completo correspondiente: bus (placa, combustible),
    metro (numero_vagones, capacidad_vagon) o cable (numero_cabina, peso_max_kg),
    no un ID. El ID raiz no cambia. Lanza ToolError si no existe.
    """
    updated = vehiculo_service.actualizar_vehiculo(vehiculo_id, dto)
    if updated is None:
        raise ToolError("Vehículo no encontrado")
    return updated


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": True, "idempotentHint": True})
@manejar_errores_mcp
def eliminar_vehiculo(vehiculo_id: BsonInt) -> EliminacionSalidaDTO:
    """Devuelve EliminacionSalidaDTO(deleted=True); lanza ToolError si no existe."""
    if not vehiculo_service.eliminar_vehiculo(vehiculo_id):
        raise ToolError("Vehículo no encontrado")
    return EliminacionSalidaDTO(deleted=True)
