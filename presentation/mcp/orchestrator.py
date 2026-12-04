"""Registra una sola vez los controllers MCP de las entidades del sistema."""

from fastmcp import FastMCP

from business.consulta_dinamica_service import ConsultaDinamicaService
from business.imagen_visual_service import ImagenVisualService
from business.multimodal_rag_service import MultimodalRAGService
from business.reporte_cu17_service import ReporteCU17Service
from business.vector_search_service import VectorSearchService
from data.gemini_client import GeminiClient
from data.image_storage_client import ImageStorageClient
from data.groq_rag_client import GroqRAGClient
from data.mongo_repository import MongoRepository
from data.reporte_cu17_repository import ReporteCU17Repository

mcp = FastMCP("transmasivo")

# Punto de composicion: una sola instancia inyectada para todos los controllers.
consulta_dinamica_service = ConsultaDinamicaService(
    generador=GeminiClient(), repository=MongoRepository("usuarios")
)
vector_search_service = VectorSearchService()
imagen_visual_service = ImagenVisualService(
    image_storage_client=ImageStorageClient(),
)
multimodal_rag_service = MultimodalRAGService(
    vector_search_service=vector_search_service,
    generator=GroqRAGClient(),
)
reporte_cu17_service = ReporteCU17Service(ReporteCU17Repository())

from .controllers import conductor_controller  # noqa: E402,F401
from .controllers import busqueda_vectorial_controller  # noqa: E402,F401
from .controllers import estacion_controller  # noqa: E402,F401
from .controllers import mantenimiento_controller  # noqa: E402,F401
from .controllers import mecanico_controller  # noqa: E402,F401
from .controllers import recarga_controller  # noqa: E402,F401
from .controllers import rag_controller  # noqa: E402,F401
from .controllers import reporte_cu17_controller  # noqa: E402,F401
from .controllers import ruta_controller  # noqa: E402,F401
from .controllers import tarjeta_controller  # noqa: E402,F401
from .controllers import turno_controller  # noqa: E402,F401
from .controllers import uso_tarjeta_controller  # noqa: E402,F401
from .controllers import usuario_controller  # noqa: E402,F401
from .controllers import vehiculo_controller  # noqa: E402,F401
from .controllers import vendedor_controller  # noqa: E402,F401

__all__ = ["mcp"]
