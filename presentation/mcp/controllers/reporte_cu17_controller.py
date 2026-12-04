from datetime import date
from typing import Literal

from models.dto.reporte_cu17.reporte_cu17_dto import ReporteCU17DTO
from models.dto.tipos_dto import Limit

from ..errors import manejar_errores_mcp
from ..orchestrator import mcp, reporte_cu17_service


@mcp.tool(annotations={"readOnlyHint": True, "destructiveHint": False})
@manejar_errores_mcp
def generar_reporte_cu17(
    desde: date,
    hasta: date,
    granularidad: Literal["diario", "mensual"] = "diario",
    limit: Limit = 100,
) -> ReporteCU17DTO:
    """Genera el reporte operativo CU-17 desde los resumenes materializados."""
    return reporte_cu17_service.generar_reporte(
        desde=desde,
        hasta=hasta,
        granularidad=granularidad,
        limit=limit,
    )
