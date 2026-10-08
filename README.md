**Students Architecture**

Proyecto de ejemplo que implementa una API REST y una interfaz MCP para gestionar estudiantes.

**Autor:** MsC Felipe Buitrago Carmona

**Afiliación:** Departamento de sistemas e informática, Facultad de Inteligencia Artificial e Ingeniería, Universidad de Caldas

**Descripción:**
- Arquitectura en capas: `presentation` (REST + MCP), `business` (servicio), `data` (repositorios), `models` (DTOs y entidades).
- Soporta persistencia en JSON y SQLite y selección dinámica mediante `.env`.

**Requisitos**
- Python 3.12+ (entorno virtual recomendado)
- Dependencias listadas en `requirements.txt`.

**Instalación rápida**
1. Crear y activar un virtualenv:

```powershell
python -m venv venv
& venv\Scripts\Activate.ps1
```

2. Instalar dependencias:

```powershell
pip install -r requirements.txt
```

**Configuración (.env)**
- Copiar el archivo [`.env.example`](/D:/UCALDAS/Backend/PreparacionAgentes/students_architecture/.env.example) a `.env` en la raíz y ajustar los valores necesarios.
- Si prefieres crear `.env` desde cero, usa esos mismos valores como referencia:

```
FASTMCP_STATELESS_HTTP=true
REPO_TYPE=json      # o sqlite
JSON_PATH=students.json
SQLITE_PATH=students.db
API_PORT=5000
MCP_PORT=9000
GEMINI_API_KEY=tu_token_de_gemini
GEMINI_MODEL=gemini-3.5-flash
```

Cambiar `REPO_TYPE` entre `json` y `sqlite` selecciona la implementación de persistencia.

Nota: después de cambiar `.env` reiniciar el servidor para que la fábrica de repositorios lo lea.

**Ejecutar API REST (desarrollo)**

```powershell
venv\Scripts\python.exe -m uvicorn main_api_rest_server:app --reload --port 5000
```

**Ejecutar servidor MCP**

```powershell
venv\Scripts\python.exe main_mcp_server.py
```

**Rutas principales (REST)**
- `GET /students` — listar estudiantes
- `POST /students` — crear estudiante
- `GET /students/{id}` — obtener estudiante
- `PUT /students/{id}` — actualizar
- `DELETE /students/{id}` — eliminar
- Ejemplos de Postman listos para importar: [postman_students_architecture_collection.json](/D:/UCALDAS/Backend/PreparacionAgentes/students_architecture/postman_students_architecture_collection.json)

Ejemplo `curl` para crear un estudiante:

```bash
curl -X POST http://localhost:5000/students -H "Content-Type: application/json" -d '{"name":"Ana","email":"ana@example.com","age":21,"career":"Ingenieria","semester":4}'
```

**Notas útiles**
- Si usas depurador (p.ej. PyCharm) y ves un `TypeError` relacionado con `loop_factory`, el arranque contiene una compatibilidad para `asyncio.run` en `main_api_rest_server.py`.
- Pydantic muestra una advertencia si usas `orm_mode` con v2; se recomienda usar `from_attributes` cuando se migre a Pydantic v2.
- Para configurar el acceso online, abre una nueva terminal y ejecuta: `cloudflared tunnel --url http://localhost:9000`.
- En otra terminal, abre el túnel: `cloudflared` imprimirá una URL pública similar a `https://abc.trycloudflare.com`.
- Luego ve a `https://claude.ai/` y, en `Ajustes > Conectores > Añadir > Añadir conector personalizado`, pega la URL obtenida agregando `/mcp` al final, por ejemplo `https://abc.trycloudflare.com/mcp`.
- La tool `consultas_avanzadas` usa `GEMINI_API_KEY` para generar SQL y ejecutar consultas de solo lectura sobre la tabla `students`.
**Configuración Claude Desktop**
Instalar Claude Desktop, luego ir a la parte inferior izquierda, donde aparece el nombre de usuario, luego sección `Configuración`, luego sección `Desarrollador`, `Editar Configuración`, y pegar el siguiente JSON.

``` json
{
  "mcpServers": {
    "students_architecture": {
      "command": "npx",
      "args": [
        "-y",
        "mcp-remote",
        "http://localhost:9000/mcp",
        "--allow-http"
      ],
      "env": {
        "MCP_TRANSPORT_STRATEGY": "http-only"
      }
    }
  },
  "preferences": {
    "coworkScheduledTasksEnabled": false,
    "sidebarMode": "chat",
    "coworkWebSearchEnabled": true,
    "ccdScheduledTasksEnabled": false
  }
}
```

**Contacto**
MsC Felipe Buitrago Carmona
felipe.buitrago@ucaldas.edu.co
Departamento de sistemas e informática
Universidad de Caldas


**GUIA DE ACTIVACIÓN CLAUDE**
1. Correr el archivo main_mcp_sever.py
2. Activar el comando: cloudflared tunnel --url http://localhost:9000
3. Copiar la URL que expone el pc a internet agregando al final /mcp
4. Ir a Claude -> Ajustes -> Conectores -> Añadir
5. Colocar el nombre del proyecto y la URL
6. Si el conector lleva mucho tiempo debe de repetir el proceso