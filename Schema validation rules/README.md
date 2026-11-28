# Validadores MongoDB

La fuente canonica es `../Script_inicializacion_TransMasivo.js`, relativa a la
raiz del repositorio. Los 18 archivos JSON de esta carpeta contienen exactamente
`{ "$jsonSchema": esquema }` del script: 17 colecciones de dominio y `Contadores`.
Los nombres de archivo conservan la convencion en espanol; los nombres de
coleccion se configuran en `configuracion.colecciones` y `configuracion.contadores`.

Las tarifas son componentes de las rutas y el tipo de usuario es un atributo,
no colecciones raiz. En `Uso_Tarjeta.json`, la estacion permanece dentro del
resumen `torniquete`; no existe un campo de estacion en la raiz.

Los JSON conservan los tipos BSON, campos requeridos, campos opcionales y
nullable, `additionalProperties` y variantes condicionales del esquema canonico.
Los valores float aceptan `double`, `int` y `long`, no `decimal`. No se agregan
enums, regex ni rangos que no figuren en el script; los limites de `int` y `long`
son implicitos en BSON.

Estos archivos son declarativos: no abren conexiones ni ejecutan un servidor.
Su comprobacion debe comparar los JSON con los esquemas del script en memoria,
sin ejecutar su llamada final a `inicializar(db)` ni acceder a MongoDB.
No es necesario iniciar la API REST, MCP ni autenticacion para verificarlos.

El script externo sigue siendo una IIFE para pegar completa en mongosh. Su
ejecucion real modifica la base configurada: hace preflight de datos existentes,
instala validadores, crea indices, carga ejemplos reanudables cuando corresponde
y sincroniza contadores mediante `$max`, sin borrar datos. Esta verificacion
estatica no ejecuta esa inicializacion.
