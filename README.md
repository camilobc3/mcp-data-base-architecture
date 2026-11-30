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
- `scripts/vectorial/`: comandos de carga de datos vectoriales y reparacion de metadatos.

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

Para embeddings CPU en Windows, si PyTorch falla al importar con
`No module named 'torch._C'`, reinstala la rueda CPU oficial:

```powershell
.\.venv\Scripts\python.exe -m pip uninstall -y torch
.\.venv\Scripts\python.exe -m pip install --no-cache-dir --index-url https://download.pytorch.org/whl/cpu "torch==2.8.0"
```

Los comandos vectoriales se ejecutan como módulos desde la raiz del proyecto.
Los archivos de datos (`raw_documents.json` y `raw_images.json`) no se incluyen
en Git y deben estar disponibles localmente:

```powershell
.\.venv\Scripts\python.exe -B -m scripts.vectorial.cargar_dataset_vectorial --validate-only
.\.venv\Scripts\python.exe -B -m scripts.vectorial.cargar_dataset_vectorial --images-only --apply
.\.venv\Scripts\python.exe -B -m scripts.vectorial.reparar_metadatos_chunks
```

El reparador solo muestra una vista previa; agrega `--apply` para guardar sus
cambios en MongoDB.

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

## Consultas dinámicas con Gemini

Además de las 61 tools convencionales descritas arriba, se incorporan 12 tools
`consultar_dinamicamente_<dominio>` (73 tools en total), una en cada controller.
Todas tienen alcance global de lectura: el dominio del controller no restringe
la colección consultada. El contexto incluye las 17 colecciones de las entidades,
sus componentes y snapshots; no incluye colecciones auxiliares como `Contadores`.

### Configuración requerida

Es necesario **generar una API key de Gemini** en
[Google AI Studio](https://aistudio.google.com/apikey) y configurarla en el archivo
local `.env` mediante `GEMINI_API_KEY`. No colocar la clave en el código ni en el
README. `.env` está excluido de Git. El modelo se configura con
`GEMINI_MODEL=gemini-2.5-flash` (valor predeterminado); puede sustituirse por otro
modelo disponible para la cuenta que admita respuestas JSON.

La integración usa la API REST de Gemini mediante `httpx`, ya incluido en las
dependencias. El servidor carga `.env` antes de construir las dependencias.
Gemini recibe la solicitud y el esquema TOON estático, no los documentos de MongoDB.

### Uso y respuesta

Por ejemplo, invocar `consultar_dinamicamente_recarga` con:

```json
{"dto": {"consulta": "Agrupa las recargas por forma de pago y suma sus montos"}}
```

Respuesta de ejemplo (los valores dependen de los datos):

```json
{"resultados": [{"_id": "EFECTIVO", "monto_total": 50000}], "total": 1}
```

**Máximo 100 documentos por respuesta dinámica**, incluso cuando el modelo genere
un límite mayor. Este límite se aplica en `MongoRepository`, tanto para `find`
como para `aggregate`; no modifica el límite de las consultas convencionales.
`total` es la cantidad efectivamente devuelta, no el total de coincidencias.
El DTO de entrada solo contiene `consulta`, sin parámetros de paginación.
Una agregación puede procesar más de 100 documentos para calcular sus resultados;
el límite corresponde a los documentos finales devueltos.

El servicio compartido depende de `GeneradorConsulta` y `Repository`; el
orchestrator inyecta `GeminiClient` y `MongoRepository`. `DATABASE_TOON` permanece
como constante dentro de `ConsultaDinamicaService` y debe actualizarse al cambiar
las entidades. Las colecciones usan nombres lógicos (por ejemplo `uso_tarjeta`)
que el repositorio resuelve mediante las variables `MONGO_*_COLLECTION` existentes.
Para consultas, documentos, imágenes y evaluaciones se admiten respectivamente
`MONGO_CONSULTAS_COLLECTION`, `MONGO_DOCUMENTOS_ORIGINALES_COLLECTION`,
`MONGO_CHUNKS_DOCUMENTOS_COLLECTION`,
`MONGO_IMAGENES_COLLECTION` y `MONGO_EVALUACIONES_COLLECTION`.

Gemini devuelve exclusivamente un objeto JSON con `coleccion`, `operacion` y
`filtro` (para `find`) o `pipeline` (para `aggregate`). Opcionalmente admite
`limite`; `find` también admite `proyeccion` y `orden`. El repositorio valida
colecciones, parámetros y operadores antes de ejecutar. Se admiten agregaciones
de lectura, incluyendo `$lookup` simple entre colecciones conocidas; no se
admiten escrituras, `$out`, `$merge`, JavaScript ni operadores fuera del contrato.
Las consultas mantienen `MONGO_QUERY_TIMEOUT_MS`; Gemini tiene timeout de 30 s.

Los resultados BSON se representan con Extended JSON de MongoDB cuando hace
falta: por ejemplo, fechas como `{"$date":"2026-01-01T00:00:00Z"}`. Las fechas
de los filtros generados también pueden usar ese formato. Una respuesta inválida
de Gemini o una consulta rechazada produce un error MCP mediante el manejador
existente. Las pruebas de esta integración usan mocks, sin consumir la API key.
