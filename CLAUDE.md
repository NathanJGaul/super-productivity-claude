# Mochi Cards MCP Server

MCP server exposing the Mochi Cards API (`https://app.mochi.cards/api/`) as Claude tools.

## Prerequisites

A valid `MOCHI_API_KEY` in the `.env` file (already configured). The key is loaded automatically via `uv run --env-file .env`.

## Tools

| Tool | Description |
|------|-------------|
| `mochi_list_cards` | List cards (filter by deck, paginate with bookmark) |
| `mochi_create_card` | Create a card (Markdown content, supports templates/cloze) |
| `mochi_get_card` | Get a card by ID |
| `mochi_update_card` | Update card content, tags, deck, fields |
| `mochi_delete_card` | Permanently delete a card |
| `mochi_list_decks` | List all decks |
| `mochi_create_deck` | Create a deck (with optional parent/view settings) |
| `mochi_get_deck` | Get a deck by ID |
| `mochi_update_deck` | Update deck name, sort, view, archive status |
| `mochi_delete_deck` | Permanently delete a deck and its cards |
| `mochi_list_templates` | List all card templates |
| `mochi_create_template` | Create a template with `<< Field >>` placeholders |
| `mochi_get_template` | Get a template by ID |
| `mochi_list_due` | List cards due for review (by date and/or deck) |

## Card Content Format

Cards use Markdown. Use `---` to separate front from back:
```
Question or term

---

Answer or definition
```

Cloze deletions: `{{c1::hidden text}}` — the `c1` group is hidden during review.

## Template Fields

When creating a card from a template, pass `fields` as:
```json
{
  "field-id-here": {"id": "field-id-here", "value": "field content"}
}
```

Use `mochi_get_template` to see the field IDs for a given template.

---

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
