#!/usr/bin/env python3
"""MCP server for Super Productivity REST API (http://127.0.0.1:3876)"""

import asyncio
import json
from typing import Any

import httpx
import mcp.types as types
from mcp.server import Server
from mcp.server.stdio import stdio_server

BASE_URL = "http://127.0.0.1:3876"

server = Server("super-productivity")


async def sp_request(
    method: str, path: str, body: dict | None = None, params: dict | None = None
) -> dict:
    async with httpx.AsyncClient(timeout=10.0) as client:
        url = f"{BASE_URL}{path}"
        response = await client.request(method, url, json=body, params=params)
        return response.json()


def ok(data: Any) -> list[types.TextContent]:
    return [types.TextContent(type="text", text=json.dumps(data, indent=2))]


def err(msg: str) -> list[types.TextContent]:
    return [types.TextContent(type="text", text=f"Error: {msg}")]


@server.list_tools()
async def list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="sp_health",
            description="Check if Super Productivity is running and ready",
            inputSchema={"type": "object", "properties": {}, "required": []},
        ),
        types.Tool(
            name="sp_status",
            description="Get current task, task ID, and total task count",
            inputSchema={"type": "object", "properties": {}, "required": []},
        ),
        types.Tool(
            name="sp_get_current_task",
            description="Get the currently active/running task",
            inputSchema={"type": "object", "properties": {}, "required": []},
        ),
        types.Tool(
            name="sp_set_current_task",
            description="Set the currently active task by ID (or pass null to clear)",
            inputSchema={
                "type": "object",
                "properties": {
                    "taskId": {
                        "type": ["string", "null"],
                        "description": "Task ID to set as current, or null to clear",
                    }
                },
                "required": ["taskId"],
            },
        ),
        types.Tool(
            name="sp_stop_tracking",
            description="Stop time tracking (clears current task)",
            inputSchema={"type": "object", "properties": {}, "required": []},
        ),
        types.Tool(
            name="sp_list_tasks",
            description="List tasks. Optionally filter by project, tag, done status, or search query",
            inputSchema={
                "type": "object",
                "properties": {
                    "projectId": {"type": "string", "description": "Filter by project ID"},
                    "tagId": {"type": "string", "description": "Filter by tag ID"},
                    "isDone": {
                        "type": "boolean",
                        "description": "Filter by completion status",
                    },
                    "search": {"type": "string", "description": "Search query"},
                },
                "required": [],
            },
        ),
        types.Tool(
            name="sp_create_task",
            description="Create a new task (or subtask if parentId is provided)",
            inputSchema={
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "Task title"},
                    "notes": {"type": "string", "description": "Task notes/description"},
                    "projectId": {"type": "string", "description": "Project to add task to"},
                    "tagIds": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Tag IDs to apply",
                    },
                    "parentId": {
                        "type": "string",
                        "description": "Parent task ID (creates a subtask)",
                    },
                    "timeEstimate": {
                        "type": "number",
                        "description": "Time estimate in milliseconds",
                    },
                    "dueDay": {
                        "type": "string",
                        "description": "Due date (YYYY-MM-DD format)",
                    },
                    "dueWithTime": {
                        "type": "number",
                        "description": "Due date+time as Unix timestamp in ms",
                    },
                    "isDone": {"type": "boolean", "description": "Mark as done"},
                },
                "required": ["title"],
            },
        ),
        types.Tool(
            name="sp_get_task",
            description="Get a specific task by ID",
            inputSchema={
                "type": "object",
                "properties": {
                    "taskId": {"type": "string", "description": "Task ID"}
                },
                "required": ["taskId"],
            },
        ),
        types.Tool(
            name="sp_update_task",
            description="Update task fields (title, notes, isDone, timeEstimate, projectId, tagIds, dueDay, etc.)",
            inputSchema={
                "type": "object",
                "properties": {
                    "taskId": {"type": "string", "description": "Task ID to update"},
                    "title": {"type": "string"},
                    "notes": {"type": "string"},
                    "isDone": {"type": "boolean"},
                    "timeEstimate": {
                        "type": "number",
                        "description": "Time estimate in milliseconds",
                    },
                    "timeSpent": {
                        "type": "number",
                        "description": "Time spent in milliseconds",
                    },
                    "projectId": {"type": "string"},
                    "tagIds": {"type": "array", "items": {"type": "string"}},
                    "dueDay": {"type": "string", "description": "YYYY-MM-DD"},
                    "dueWithTime": {"type": "number", "description": "Unix ms timestamp"},
                    "plannedAt": {"type": "number", "description": "Unix ms timestamp"},
                },
                "required": ["taskId"],
            },
        ),
        types.Tool(
            name="sp_delete_task",
            description="Delete a task (and its subtasks)",
            inputSchema={
                "type": "object",
                "properties": {
                    "taskId": {"type": "string", "description": "Task ID to delete"}
                },
                "required": ["taskId"],
            },
        ),
        types.Tool(
            name="sp_start_task",
            description="Start tracking time on a task (sets it as current task)",
            inputSchema={
                "type": "object",
                "properties": {
                    "taskId": {"type": "string", "description": "Task ID to start"}
                },
                "required": ["taskId"],
            },
        ),
        types.Tool(
            name="sp_archive_task",
            description="Move a task to the archive",
            inputSchema={
                "type": "object",
                "properties": {
                    "taskId": {"type": "string", "description": "Task ID to archive"}
                },
                "required": ["taskId"],
            },
        ),
        types.Tool(
            name="sp_restore_task",
            description="Restore a task from the archive",
            inputSchema={
                "type": "object",
                "properties": {
                    "taskId": {"type": "string", "description": "Task ID to restore"}
                },
                "required": ["taskId"],
            },
        ),
        types.Tool(
            name="sp_list_projects",
            description="List all projects (optionally search by name)",
            inputSchema={
                "type": "object",
                "properties": {
                    "search": {"type": "string", "description": "Search query"}
                },
                "required": [],
            },
        ),
        types.Tool(
            name="sp_list_tags",
            description="List all tags (optionally search by name)",
            inputSchema={
                "type": "object",
                "properties": {
                    "search": {"type": "string", "description": "Search query"}
                },
                "required": [],
            },
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    try:
        match name:
            case "sp_health":
                return ok(await sp_request("GET", "/health"))

            case "sp_status":
                return ok(await sp_request("GET", "/status"))

            case "sp_get_current_task":
                return ok(await sp_request("GET", "/task-control/current"))

            case "sp_set_current_task":
                task_id = arguments.get("taskId")
                return ok(
                    await sp_request("POST", "/task-control/current", {"taskId": task_id})
                )

            case "sp_stop_tracking":
                return ok(await sp_request("POST", "/task-control/stop"))

            case "sp_list_tasks":
                params = {k: v for k, v in arguments.items() if v is not None}
                return ok(await sp_request("GET", "/tasks", params=params or None))

            case "sp_create_task":
                return ok(await sp_request("POST", "/tasks", arguments))

            case "sp_get_task":
                task_id = arguments["taskId"]
                return ok(await sp_request("GET", f"/tasks/{task_id}"))

            case "sp_update_task":
                task_id = arguments.pop("taskId")
                return ok(await sp_request("PATCH", f"/tasks/{task_id}", arguments))

            case "sp_delete_task":
                task_id = arguments["taskId"]
                return ok(await sp_request("DELETE", f"/tasks/{task_id}"))

            case "sp_start_task":
                task_id = arguments["taskId"]
                return ok(await sp_request("POST", f"/tasks/{task_id}/start"))

            case "sp_archive_task":
                task_id = arguments["taskId"]
                return ok(await sp_request("POST", f"/tasks/{task_id}/archive"))

            case "sp_restore_task":
                task_id = arguments["taskId"]
                return ok(await sp_request("POST", f"/tasks/{task_id}/restore"))

            case "sp_list_projects":
                params = arguments if arguments.get("search") else None
                return ok(await sp_request("GET", "/projects", params=params))

            case "sp_list_tags":
                params = arguments if arguments.get("search") else None
                return ok(await sp_request("GET", "/tags", params=params))

            case _:
                return err(f"Unknown tool: {name}")

    except httpx.ConnectError:
        return err("Cannot connect to Super Productivity at http://127.0.0.1:3876 — is the app running?")
    except httpx.TimeoutException:
        return err("Request to Super Productivity timed out")
    except Exception as e:
        return err(str(e))


async def main():
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(main())
