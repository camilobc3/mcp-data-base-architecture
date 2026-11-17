"""Registra una sola vez los controllers MCP de las entidades del sistema."""

from fastmcp import FastMCP

mcp = FastMCP("transmasivo")

from .controllers import conductor_controller  # noqa: E402,F401
from .controllers import estacion_controller  # noqa: E402,F401
from .controllers import mantenimiento_controller  # noqa: E402,F401
from .controllers import mecanico_controller  # noqa: E402,F401
from .controllers import recarga_controller  # noqa: E402,F401
from .controllers import ruta_controller  # noqa: E402,F401
from .controllers import tarjeta_controller  # noqa: E402,F401
from .controllers import turno_controller  # noqa: E402,F401
from .controllers import uso_tarjeta_controller  # noqa: E402,F401
from .controllers import usuario_controller  # noqa: E402,F401
from .controllers import vehiculo_controller  # noqa: E402,F401
from .controllers import vendedor_controller  # noqa: E402,F401

__all__ = ["mcp"]
