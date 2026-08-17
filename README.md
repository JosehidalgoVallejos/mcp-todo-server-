# mcp-todo-server

Servidor MCP básico para gestión de tareas pendientes, desarrollado como parte
del Trabajo Extraclase 1 (MCP) — Programación IV, Universidad Nacional de Costa Rica.

## Capacidades expuestas

| Tipo | Nombre | Descripción |
|---|---|---|
| Resource | `tasks://all` | Retorna la lista completa de tareas en formato JSON |
| Tool | `add_task` | Agrega una nueva tarea (nombre, descripción, prioridad) |
| Tool | `complete_task` | Marca una tarea como completada dado su ID |
| Prompt | `daily_summary` | Genera una plantilla de resumen diario de tareas |

## Instalación

```bash
git clone <url-de-tu-repositorio>
cd mcp-todo-server
python -m venv venv
source venv/bin/activate      # En Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Ejecución manual (para pruebas rápidas)

```bash
mcp dev server.py
```

Esto abre el MCP Inspector en el navegador, donde se pueden probar el resource,
las dos tools y el prompt sin necesidad de un cliente completo.

## Ejecución vía stdio (para integrarlo a un cliente como Claude Desktop)

```bash
python server.py
```

## Integración con Claude Desktop

Agregar la siguiente entrada en `claude_desktop_config.json`
(ver sección 3.3 del documento de solución para el detalle completo):

```json
{
  "mcpServers": {
    "todo-server": {
      "command": "python",
      "args": ["/ruta/absoluta/a/mcp-todo-server/server.py"]
    }
  }
}
```

## Estructura del proyecto

```
mcp-todo-server/
├── server.py          # Servidor MCP principal
├── tasks.json          # Almacenamiento de tareas
├── requirements.txt    # Dependencias
└── README.md           # Este archivo
```

## Pruebas realizadas

1. Consulta del resource `tasks://all` → devuelve las tareas semilla.
2. Llamado a `add_task("Estudiar Física", "Repasar cinemática", "alta")` →
   confirma creación con id autoincremental.
3. Llamado a `complete_task(1)` → marca la tarea #1 como completada y agrega
   `completed_at`.
4. Invocación del prompt `daily_summary` → genera el resumen agrupado por
   prioridad.

*(Adjuntar aquí las capturas de pantalla del MCP Inspector o de Claude Desktop
mostrando cada una de estas cuatro pruebas — ver Ejercicio 3.)*
