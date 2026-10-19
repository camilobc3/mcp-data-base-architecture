"""Registra las herramientas MCP de las entidades del sistema."""

from fastmcp import FastMCP

mcp = FastMCP("transmasivo")

from . import conductor_tools  # noqa: E402,F401
from . import estacion_tools  # noqa: E402,F401
from . import mantenimiento_tools  # noqa: E402,F401
from . import mecanico_tools  # noqa: E402,F401
from . import recarga_tools  # noqa: E402,F401
from . import ruta_tools  # noqa: E402,F401
from . import tarjeta_tools  # noqa: E402,F401
from . import turno_tools  # noqa: E402,F401
from . import uso_tarjeta_tools  # noqa: E402,F401
from . import usuario_tools  # noqa: E402,F401
from . import vehiculo_tools  # noqa: E402,F401
from . import vendedor_tools  # noqa: E402,F401

__all__ = ["mcp"]
