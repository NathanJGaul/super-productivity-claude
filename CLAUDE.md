# Super Productivity MCP Server

MCP server exposing Super Productivity's REST API (`http://127.0.0.1:3876`) as Claude tools.

## Prerequisites

Super Productivity desktop app must be running with the REST API enabled (Settings → Advanced → Enable REST API).

## Tools

| Tool | Description |
|------|-------------|
| `sp_health` | Check if SP is running |
| `sp_status` | Get current task + task count |
| `sp_get_current_task` | Get active task |
| `sp_set_current_task` | Set active task by ID (or null) |
| `sp_stop_tracking` | Stop time tracking |
| `sp_list_tasks` | List tasks (filter by project/tag/done/search) |
| `sp_create_task` | Create task or subtask |
| `sp_get_task` | Get task by ID |
| `sp_update_task` | Update task fields |
| `sp_delete_task` | Delete task |
| `sp_start_task` | Start tracking a task |
| `sp_archive_task` | Archive a task |
| `sp_restore_task` | Restore archived task |
| `sp_list_projects` | List projects |
| `sp_list_tags` | List tags |

## Setup

```bash
uv sync
```

Server is registered in `.mcp.json` and auto-starts with Claude Code.
