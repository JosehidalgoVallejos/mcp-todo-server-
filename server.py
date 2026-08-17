"""
mcp-todo-server
================
Servidor MCP básico que expone:
  - Resource: lista de tareas pendientes (tasks.json)
  - Tool: add_task(name, description, priority)
  - Tool: complete_task(task_id)
  - Prompt: daily_summary

Requiere: pip install mcp
Ejecución (stdio): python server.py
"""

import json
import os
from datetime import datetime, timezone
from typing import Literal

from mcp.server.fastmcp import FastMCP

TASKS_FILE = os.path.join(os.path.dirname(__file__), "tasks.json")

mcp = FastMCP("todo-server")


# ---------------------------------------------------------------------------
# Utilidades de almacenamiento
# ---------------------------------------------------------------------------
def _load_tasks() -> list[dict]:
    if not os.path.exists(TASKS_FILE):
        return []
    with open(TASKS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def _save_tasks(tasks: list[dict]) -> None:
    with open(TASKS_FILE, "w", encoding="utf-8") as f:
        json.dump(tasks, f, ensure_ascii=False, indent=2)


def _next_id(tasks: list[dict]) -> int:
    return (max((t["id"] for t in tasks), default=0)) + 1


# ---------------------------------------------------------------------------
# Resource: expone la lista de tareas como dato de solo lectura
# ---------------------------------------------------------------------------
@mcp.resource("tasks://all")
def get_tasks() -> str:
    """Retorna la lista completa de tareas almacenadas en tasks.json."""
    tasks = _load_tasks()
    return json.dumps(tasks, ensure_ascii=False, indent=2)


# ---------------------------------------------------------------------------
# Tool 1: add_task
# ---------------------------------------------------------------------------
@mcp.tool()
def add_task(
    name: str,
    description: str,
    priority: Literal["alta", "media", "baja"] = "media",
) -> str:
    """
    Agrega una nueva tarea pendiente.

    Args:
        name: Nombre corto de la tarea.
        description: Descripción detallada de la tarea.
        priority: Prioridad de la tarea (alta, media, baja).
    """
    tasks = _load_tasks()
    new_task = {
        "id": _next_id(tasks),
        "name": name,
        "description": description,
        "priority": priority,
        "completed": False,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    tasks.append(new_task)
    _save_tasks(tasks)
    return f"Tarea creada con éxito: #{new_task['id']} - {name} (prioridad: {priority})"


# ---------------------------------------------------------------------------
# Tool 2: complete_task
# ---------------------------------------------------------------------------
@mcp.tool()
def complete_task(task_id: int) -> str:
    """
    Marca una tarea como completada dado su ID.

    Args:
        task_id: Identificador numérico de la tarea a completar.
    """
    tasks = _load_tasks()
    for task in tasks:
        if task["id"] == task_id:
            if task["completed"]:
                return f"La tarea #{task_id} ya estaba marcada como completada."
            task["completed"] = True
            task["completed_at"] = datetime.now(timezone.utc).isoformat()
            _save_tasks(tasks)
            return f"Tarea #{task_id} ('{task['name']}') marcada como completada."
    return f"No se encontró ninguna tarea con id {task_id}."


# ---------------------------------------------------------------------------
# Prompt: daily_summary
# ---------------------------------------------------------------------------
@mcp.prompt()
def daily_summary() -> str:
    """Genera una plantilla de prompt para resumir el estado actual de las tareas."""
    tasks = _load_tasks()
    pending = [t for t in tasks if not t["completed"]]
    completed = [t for t in tasks if t["completed"]]

    lines = [
        "Genera un resumen diario del estado de las tareas con la siguiente información:",
        f"- Total de tareas: {len(tasks)}",
        f"- Pendientes: {len(pending)}",
        f"- Completadas: {len(completed)}",
        "",
        "Tareas pendientes por prioridad:",
    ]
    for prio in ("alta", "media", "baja"):
        items = [t for t in pending if t["priority"] == prio]
        if items:
            lines.append(f"  {prio.upper()}:")
            for t in items:
                lines.append(f"    - #{t['id']} {t['name']}: {t['description']}")

    lines.append("")
    lines.append(
        "Redacta un resumen breve, en tono profesional, destacando qué tareas de "
        "alta prioridad requieren atención inmediata."
    )
    return "\n".join(lines)


if __name__ == "__main__":
    mcp.run(transport="stdio")
