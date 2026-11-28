# AGENTS.md

## Proyecto
- Plataforma académica de transporte masivo con MongoDB y MCP (Streamable HTTP, endpoint `/mcp`).
- Python 3.12+; dependencias fijadas en `requirements.txt` (`mcp==1.27.0`, `fastmcp==3.2.4`).
- Capas: `presentation/mcp/` (tools/controllers MCP), `business/` (reglas, IDs, relaciones), `data/` (repos Mongo), `models/` (entidades, DTOs, mappers). No saltar capas ni mezclar responsabilidades.

## Comandos
- Instalar: `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`
- Ejecutar MCP: `.\.venv\Scripts\python.exe -B main_mcp_server.py` (carga `.env`; usa `.env.example` como base).
- Pruebas: `.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v`
- No hay lint/typecheck/CI configurados en el repo; no inventes comandos. Informa qué pruebas ejecutaste y su resultado real.

## Arquitectura y contratos
- Entrada MCP: `main_mcp_server.py` y `presentation/mcp/orchestrator.py`; `presentation/mcp/tools.py` es shim de compatibilidad.
- Controllers: handlers sync, `@mcp.tool` con annotations y `@manejar_errores_mcp` (`presentation/mcp/errors.py`); devuelven DTOs tipados o `EliminacionSalidaDTO`; faltantes/errores controlados como `ToolError`.
- Services: validan, resuelven relaciones por ID, construyen snapshots, asignan `_id` con `ContadorService`; usan `data/entity_document.py`. Repos extienden `MongoRepository`; `UsuarioRepository.query` restringe campos permitidos.

## Convenciones críticas
- Antes de cambiar MCP/transporte, revisa `README.md`, `main_mcp_server.py` y `presentation/mcp/`. Antes de cambiar/crear mappers, revisa `guia_mappers_python.md` y mappers existentes.
- DTOs heredan `DTOBase` (`extra="forbid"`, alias/poblado por nombre, fechas UTC, validación numérica BSON). Usa `BsonInt/Limit/Offset` de `models/dto/tipos_dto.py`. Updates son reemplazo completo, no parche.
- Listados/consultas: `limit=100, offset=0`, máx. 1000. `consultar_usuarios` solo acepta filtro JSON seguro con operadores/campos permitidos; no JS ni operadores arbitrarios.
- `UsoTarjeta` selecciona el torniquete dentro de `estacion_id`, no por búsqueda global. Relaciones se guardan como snapshots/resúmenes según el diseño existente.
- Pruebas no requieren Mongo real; para cambios, revisa tests relacionados (`test_mcp_*`, `test_services.py`, `test_persistence.py`, `test_repository_contracts.py`, DTO tests).
