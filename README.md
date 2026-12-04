# TransMasivo MCP

Proyecto academico con arquitectura por capas y persistencia MongoDB. Expone
61 tools MCP para 12 dominios: usuario, vendedor, conductor, mecanico, estacion,
vehiculo, ruta, tarjeta, recarga, uso de tarjeta, turno y mantenimiento.
Cada dominio ofrece crear, listar, obtener, actualizar y eliminar; usuario
incluye ademas `consultar_usuarios` con un filtro JSON de MongoDB. Hay cuatro
tools adicionales de búsqueda vectorial.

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

### Índices y búsqueda vectorial

Las búsquedas usan las colecciones y entidades de este repositorio, no los
nombres del notebook de clase:

- `chunks_documentos.embedding`: 384 dimensiones, similitud `cosine`. El índice
  actual `vs_chunks_documentos_embedding` corresponde al índice solicitado para
  documentos; sus
  filtros reales son `estrategia_chunking`, `vehiculo_id`, `estacion_id`,
  `tipo_dano_relacionado`, `tipo_documento` y `modalidad`.
- `imagenes`: un único índice Vector Search llamado `vs_imagenes_embedding_imagen`
  incluye los dos campos vectoriales (`embedding_imagen` y `embedding_texto`,
  ambos de 512 dimensiones y `cosine`) para no consumir dos espacios de índice.
  Los filtros existentes están en `metadata.vehiculo_id`,
  `metadata.mantenimiento_id`, `metadata.estacion_id` y `metadata.tipo_dano`.
- También se puede crear un índice de texto MongoDB sobre
  `chunks_documentos.contenido_chunk`, configurado para español. Este no
  reemplaza el Vector Search.

El esquema actual **no tiene** `metadata.vehiculo_id` en chunks ni los campos
`metadata.tipo_vehiculo`, `metadata.modo_transporte`, `vigencia`, `fecha`,
`idioma` o `contenido_texto` para documentos. Por tanto, el provisionador no
crea filtros o índices tradicionales con esos nombres heredados: en modo de
verificación informa si existen en `chunks_documentos` o `documentos_originales`.
El índice compuesto `{fecha: 1, idioma: 1}` requiere primero añadir esos campos
al modelo y a los datos si sigue siendo un requisito. No se debe crear sobre
campos que la aplicación no escribe.

Configura `MONGO_CHUNKS_VECTOR_INDEX` y `MONGO_IMAGENES_VECTOR_INDEX` en `.env`
con los nombres exactos de los índices vectoriales de Atlas. El provisionador
también verifica el índice de texto tradicional de `contenido_chunk`. El
comando siguiente solo verifica; no crea ni modifica índices:

```powershell
.\.venv\Scripts\python.exe -B -m scripts.vectorial.gestionar_indices
```

Si la verificación confirma que faltan índices, créalos explícitamente con:

```powershell
.\.venv\Scripts\python.exe -B -m scripts.vectorial.gestionar_indices --apply
```

`--apply` crea los índices que faltan, pero no reemplaza índices existentes. Si
encuentra una definición vectorial equivalente con otro nombre, informa el
nombre para que se configure en `.env` en vez de crear un duplicado. Atlas debe
mostrar los índices Vector Search como `READY`.

El índice de texto debe usar `default_language=spanish`. Si la verificación
informa `LANGUAGE_MISMATCH:english`, reemplaza únicamente ese índice con el
siguiente comando:

```powershell
.\.venv\Scripts\python.exe -B -m scripts.vectorial.gestionar_indices --rebuild-spanish-text-index
```

La operación elimina y recrea solo el índice de texto de
`chunks_documentos.contenido_chunk`; no elimina ni modifica documentos, chunks o
índices vectoriales. La búsqueda léxica puede estar temporalmente indisponible
mientras Atlas reconstruye el índice.

### Búsqueda híbrida de documentos

La tool de solo lectura `buscar_documentos_hibrida` combina dos recuperaciones
independientes sobre `chunks_documentos`: MongoDB `$text` encuentra coincidencias
léxicas en `contenido_chunk`, usando el índice tradicional configurado para
español;
Vector Search (`$vectorSearch`) encuentra similitud semántica con MiniLM. Ambas
listas se combinan con Reciprocal Rank Fusion (RRF), deduplicando por `doc_id` y
`chunk_id`. Así se evitan mezclar directamente puntuaciones con escalas
distintas. `score_textual` y `score_vectorial` son las puntuaciones originales
de cada motor; `score_hibrido` y las posiciones muestran la fusión.

La búsqueda híbrida no requiere crear otro índice Atlas Search ni cambiar los
índices vectoriales existentes. Su parte léxica se limita al contenido de los
chunks, que es el campo cubierto por el índice tradicional.

El RAG usa esta recuperación híbrida para ordenar sus chunks de evidencia. Las
imágenes siguen recuperándose por su búsqueda vectorial existente. Las
evaluaciones RAG identifican el método como `RAG_HIBRIDA` y conservan el score
RRF, los scores de cada motor y sus posiciones. Para comparar con resultados
vectoriales anteriores, inicia un benchmark con un `run_id` nuevo.

El MCP registra estas tools de solo lectura:

- `buscar_documentos`: consulta textual con MiniLM y filtros de chunk soportados
  por el modelo actual.
- `buscar_documentos_hibrida`: combina búsqueda léxica y vectorial de chunks
  mediante RRF y devuelve ambas puntuaciones más la puntuación fusionada.
- `buscar_documentos_y_evaluar`: ejecuta una búsqueda vectorial y además guarda
  sus chunks, scores y ranking en `evaluaciones`. Devuelve `consulta_id`,
  `evaluacion_id` y `run_id` para localizar los registros. No genera respuesta
  con Groq, por lo que `respuesta_generada` y `evidencia_suficiente` quedan en
  `null`. Esta herramienta escribe en la base de datos; usa `buscar_documentos`
  si solo necesitas consultar sin crear una evaluación.
- `comparar_estrategias_rag`: ejecuta la misma pregunta por separado con
  `sentence_aware` y `semantic`, usando el mismo top-k y filtros. Devuelve para
  cada estrategia la respuesta generada y los chunks recuperados con sus scores.
  Es una comparación textual (sin imágenes) para aislar la estrategia de
  chunking; realiza dos solicitudes a Groq. El MCP no declara un ganador ni
  calcula Recall@k/nDCG: la respuesta de cada estrategia y su evidencia quedan
  disponibles para inspección, y cada ejecución se registra en `consultas`.
- `buscar_imagenes_por_texto`: consulta CLIP contra `embedding_texto` y devuelve
  cada resultado junto con su imagen como contenido MCP nativo.
- `buscar_imagenes_similares`: acepta exactamente uno entre `imagen_id`,
  `imagen_url` o `ruta_archivo`, consulta `embedding_imagen` y muestra las
  imágenes coincidentes.
- `buscar_texto_por_imagen`: acepta las mismas fuentes de imagen y consulta
  `embedding_texto` con el embedding visual CLIP y devuelve solo las
  descripciones y metadatos textuales relacionados.

Al usar `ruta_archivo`, el archivo debe existir en la máquina donde corre el
servidor MCP. En Windows se aceptan rutas locales absolutas como
`C:\Users\usuario\Downloads\autobus.jpg`; adjuntar el archivo en Claude no lo
copia automáticamente al equipo del servidor.

El flujo es controller MCP -> `VectorSearchService` -> repositorio de la
coleccion (`DocumentoChunkRepository` o `ImagenRepository`). Los repositorios
convierten las proyecciones MongoDB en entidades de resultado y los mappers las
transforman en DTOs; la obtencion de `embedding_imagen` por ID tambien queda
encapsulada en `ImagenRepository`.

Las búsquedas que devuelven imágenes incluyen código, descripción, score y
metadatos junto a bloques MCP de imagen en la misma respuesta; envían los bytes
de la imagen en vez de pedirle al modelo que la vuelva a abrir desde una URL.
El controller pasa los resultados de `VectorSearchService` a
`ImagenVisualService`, que descarga las imágenes en memoria mediante
`ImageStorageClient`. El cliente valida HTTPS, redirecciones, dirección
pública, MIME, formato y tamaño; no guarda bytes ni Base64 en MongoDB. Las URLs
públicas de vista de Google Drive se convierten a URLs de descarga. Se permite
mostrar hasta tres imágenes y 10 MiB en total; cada descarga también tiene un
máximo de 10 MiB. Si el almacenamiento devuelve HTML en vez de una imagen, se
devuelve un error explícito.

Las búsquedas de documentos devuelven hasta 100 resultados tipados, sin incluir
los vectores completos. Las búsquedas de imágenes devuelven hasta tres
coincidencias para adjuntar sus imágenes y metadatos en una sola respuesta.
Las URLs de imagen usadas para búsqueda o visualización deben resolver a una
dirección pública.

### RAG multimodal

La tool de solo lectura `responder_pregunta_rag` recupera chunks con MiniLM e
imágenes relacionadas con CLIP para una pregunta de texto. Envía los fragmentos
y hasta tres imágenes recuperadas a Groq para generar una respuesta basada en
esa evidencia. La respuesta incluye referencias a las fuentes; si no se recupera
evidencia, no se invoca el modelo. Las URLs de imagen enviadas a Groq deben usar
HTTPS y ser accesibles por el proveedor.

Configura `GROQ_API_KEY` y un modelo de Groq con soporte de imágenes en `.env`;
`GROQ_MODEL` usa `qwen/qwen3.8-27b` como valor inicial. Los documentos e imágenes
recuperados se envían a Groq, por lo que se deben usar únicamente datos que
esté permitido compartir con ese proveedor. La búsqueda de imagen como entrada
directa no forma parte de esta primera versión.

Genera la clave en [GroqCloud](https://console.groq.com/keys), guárdala solo en
el `.env` local y ajusta `GROQ_TIMEOUT_SECONDS` si el proveedor tarda más de lo
esperado. La tool `responder_pregunta_rag` acepta `pregunta`,
`limit_documentos` (1–10), `limit_imagenes` (0–3) y opcionalmente
`estrategia_chunking`, `modalidad` y `tipo_documento`.

### Registro de consultas y benchmark CP

Las herramientas MCP `consultar_dinamicamente_*`, las búsquedas vectoriales y
híbridas, `responder_pregunta_rag` y `comparar_estrategias_rag` registran cada ejecución en `consultas`,
incluyendo herramienta, parámetros, estado, duración, cantidad de resultados y
la evidencia devuelta cuando aplica. Las fallidas también se registran con
estado `FALLIDA`. En búsquedas por imagen se guarda el tipo de origen, no la ruta
local ni la URL de entrada.

El archivo `scripts/vectorial/benchmark_cp_cases.json` contiene CP-01..CP-10.
El ejecutor compara RAG solo textual (sin imágenes) con `sentence_aware` y
`semantic`, usando el mismo top-k (5), modalidad y tipo de documento por caso.
Guarda cada resultado en `evaluaciones`: chunks, scores, ranking, respuesta,
estado de suficiencia de evidencia y `run_id`. No calcula métricas de calidad
artificiales; `metricas` queda sin valor hasta una evaluación posterior.
El benchmark CP ejecuta el RAG con recuperación híbrida y guarda sus resultados
en `evaluaciones`, distinguiéndolos de ejecuciones vectoriales previas por
`tipo_busqueda`.

Antes de ejecutar, actualiza en MongoDB Atlas los validadores de `consultas` y
`evaluaciones` usando los archivos `Schema validation rules/Consultas.json` y
`Schema validation rules/Evaluaciones.json`. El preflight de CP-05 y CP-10
revisa los documentos originales y detiene el benchmark si encuentra esos
temas; si ocurre, reemplaza el caso por otro tema ausente antes de ejecutar.

Desde la raíz del proyecto, con `.env` configurado y MongoDB/Atlas accesible:

```powershell
# Solo revisa el corpus; no escribe consultas ni evaluaciones.
.\.venv\Scripts\python.exe -B -m scripts.vectorial.ejecutar_benchmark_rag

# Inserta los casos que falten y ejecuta las 20 comparaciones.
.\.venv\Scripts\python.exe -B -m scripts.vectorial.ejecutar_benchmark_rag --apply

# Si se interrumpe, reutiliza el run_id impreso por la ejecución anterior.
.\.venv\Scripts\python.exe -B -m scripts.vectorial.ejecutar_benchmark_rag --apply --run-id <run_id>
```

Los casos existentes no se sobrescriben: si un código CP ya existe con otra
pregunta o filtros, el ejecutor se detiene y pide resolver la discrepancia.

### Reporte operativo CU-17

La tool de solo lectura `generar_reporte_cu17` acepta `desde`, `hasta`
(fechas inclusivas en UTC), `granularidad` (`diario` o `mensual`) y `limit`.
Devuelve usos y monto descontado por estación, recargas y monto recargado por
estación, y turnos agrupados por ruta y vehículo. Estas secciones se mantienen
separadas porque los documentos de `UsoTarjeta` no contienen una relación con
la ruta o el vehículo de cada uso.

El refresco específico de CU-17 ejecuta agregaciones con `$match`, `$lookup`,
`$group` y `$project`, combina las secciones con `$unionWith` y materializa el
resultado en `MONGO_CU17_SUMMARY_COLLECTION` (por defecto `resumen_cu17`)
mediante `$out`. No modifica las colecciones transaccionales ni cambia el
pipeline genérico de consultas dinámicas, que continúa siendo de solo lectura.

Para verificar el comando sin modificar MongoDB:

```powershell
.\.venv\Scripts\python.exe -B -m scripts.reportes.refrescar_resumen_cu17
```

Para recalcular el resumen explícitamente:

```powershell
.\.venv\Scripts\python.exe -B -m scripts.reportes.refrescar_resumen_cu17 --apply
```

El refresco debe ejecutarse fuera de la ruta crítica de accesos y recargas.
Puede programarse en el Programador de tareas de Windows cada 15 minutos, con
la opción de no iniciar una nueva instancia si la anterior sigue ejecutándose.
La programación del sistema operativo no se configura automáticamente. El
refresco completo lee las colecciones fuente; hay que medir su impacto y la
latencia del reporte con datos representativos de Atlas antes de afirmar que
cumple el objetivo de menos de cinco segundos.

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

Además de las 61 tools convencionales, las cuatro tools vectoriales, la tool
híbrida `buscar_documentos_hibrida`, las tools RAG `responder_pregunta_rag` y
`comparar_estrategias_rag`, `buscar_documentos_y_evaluar`, y la tool CU-17
`generar_reporte_cu17`, se incorporan 12 tools
`consultar_dinamicamente_<dominio>` (82 tools en total).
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
