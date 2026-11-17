# TransMasivo MCP

Proyecto academico con arquitectura por capas y persistencia MongoDB. Expone
61 tools MCP para 12 dominios: usuario, vendedor, conductor, mecanico, estacion,
vehiculo, ruta, tarjeta, recarga, uso de tarjeta, turno y mantenimiento.
Cada dominio ofrece crear, listar, obtener, actualizar y eliminar; usuario
incluye ademas `consultar_usuarios` con un filtro JSON de MongoDB.

**Arquitectura**
- `presentation/mcp/controllers/`: contratos y tools MCP registrados por `orchestrator.py`.
- `business/`: validaciones, relaciones, snapshots e IDs mediante contadores.
- `data/`: repositorios MongoDB y conversion entre documentos y entidades.
- `models/`: entidades, DTOs de entrada/salida/actualizacion y mappers.

Las actualizaciones reemplazan el recurso completo, no son parches parciales.
Los listados aceptan `limit=100` y `offset=0`. Las relaciones se reciben como
IDs y se guardan como snapshots; UsoTarjeta selecciona el torniquete dentro
de `estacion_id`, no mediante una busqueda global.

Las tools declaran su DTO de salida y devuelven errores MCP reales (`isError`),
no diccionarios de error dentro de una respuesta exitosa. Los detalles de fallos
internos se registran en la terminal del servidor. Los handlers son sincronos
y FastMCP los ejecuta en su pool de hilos para no bloquear el event loop.
Los listados y `consultar_usuarios` admiten hasta 1000 registros por pagina;
la consulta admite operadores de comparacion y logicos sobre campos de usuario,
no JavaScript ni operadores arbitrarios. Los enteros deben pertenecer al rango
BSON de 64 bits; las fechas de entrada/salida se normalizan a UTC.

**Inicio Local**
Requiere Python 3.12+ y MongoDB local o una instancia de pruebas accesible.
Desde la raiz del proyecto, en PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -B main_mcp_server.py
```

`.env.example` documenta las colecciones y la conexion. Los valores principales
son `MONGO_URI=mongodb://localhost:27017`, `MONGO_DATABASE=TransMasivo` y
`MCP_PORT=9000`. Los timeouts en milisegundos son
`MONGO_SERVER_SELECTION_TIMEOUT_MS=5000`, `MONGO_QUERY_TIMEOUT_MS=5000` y
`MONGO_SOCKET_TIMEOUT_MS=10000`.

**Conexion MCP**
El transporte es HTTP (Streamable HTTP), con endpoint
`http://localhost:9000/mcp`. No hay API REST de dominio ni endpoints Student.
Un cliente compatible con MCP HTTP puede conectarse directamente; para un
cliente que requiere un proceso local se puede usar:

```json
{
  "mcpServers": {
    "transmasivo": {
      "command": "npx",
      "args": ["-y", "mcp-remote", "http://localhost:9000/mcp", "--allow-http"]
    }
  }
}
```

No se incorpora autenticacion por pedido explicito para este ejercicio
academico. Usar exclusivamente datos sinteticos y un entorno aislado: no
exponer datos reales, el puerto MCP ni tuneles publicos a redes no confiables.

**Pruebas**
```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
```

Las pruebas de servicios y persistencia usan repositorios en memoria y mocks;
no requieren modificar datos reales de MongoDB.

como puedo conectar chat gpt a mi mcp con estos pasos:
**GUIA DE ACTIVACIÓN CLAUDE**
1. Correr el archivo main_mcp_sever.py
2. Activar el comando: cloudflared tunnel --url http://localhost:9000
3. Copiar la URL que expone el pc a internet agregando al final /mcp
4. Ir a Claude -> Ajustes -> Conectores -> Añadir
5. Colocar el nombre del proyecto y la URL
6. Si el conector lleva mucho tiempo debe de repetir el proceso