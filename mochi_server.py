#!/usr/bin/env python3
"""MCP server for Mochi Cards API (https://app.mochi.cards/api/)"""

import asyncio
import json
import os
from typing import Any

import httpx
import mcp.types as types
from mcp.server import Server
from mcp.server.stdio import stdio_server

BASE_URL = "https://app.mochi.cards/api"
API_KEY = os.environ.get("MOCHI_API_KEY", "")

server = Server("mochi-cards")


def _auth() -> httpx.BasicAuth:
    return httpx.BasicAuth(API_KEY, "")


async def mochi_request(
    method: str,
    path: str,
    body: dict | None = None,
    params: dict | None = None,
) -> Any:
    async with httpx.AsyncClient(timeout=30.0) as client:
        url = f"{BASE_URL}{path}"
        kwargs: dict = {"auth": _auth()}
        if params:
            kwargs["params"] = {k: v for k, v in params.items() if v is not None}
        if body is not None:
            kwargs["json"] = body
            kwargs["headers"] = {"Content-Type": "application/json"}
        response = await client.request(method, url, **kwargs)
        response.raise_for_status()
        if response.content:
            return response.json()
        return {"status": "ok"}


_BOOL_KEYS = {"review-reverse", "archived", "show-sides"}


def _remap(args: dict) -> dict:
    """Rename schema-safe bool keys back to Mochi API keys (with trailing '?')."""
    out = {}
    for k, v in args.items():
        out[f"{k}?" if k in _BOOL_KEYS else k] = v
    return out


def ok(data: Any) -> list[types.TextContent]:
    return [types.TextContent(type="text", text=json.dumps(data, indent=2))]


def err(msg: str) -> list[types.TextContent]:
    return [types.TextContent(type="text", text=f"Error: {msg}")]


@server.list_tools()
async def list_tools() -> list[types.Tool]:
    return [
        # ── Cards ─────────────────────────────────────────────────────────────
        types.Tool(
            name="mochi_list_cards",
            description=(
                "List cards. Optionally filter by deck. Use bookmark for pagination."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "deck-id": {"type": "string", "description": "Filter by deck ID"},
                    "limit": {
                        "type": "integer",
                        "description": "Number of cards per page (default 10)",
                    },
                    "bookmark": {
                        "type": "string",
                        "description": "Pagination cursor from previous response",
                    },
                },
                "required": [],
            },
        ),
        types.Tool(
            name="mochi_create_card",
            description=(
                "Create a new flashcard. Content is Markdown; use '---' to separate "
                "front and back. For template cards, pass field values in the fields map."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "content": {
                        "type": "string",
                        "description": (
                            "Markdown content. Separate front/back with '---'. "
                            "Use {{c1::text}} for cloze deletions."
                        ),
                    },
                    "deck-id": {"type": "string", "description": "Deck ID to add the card to"},
                    "template-id": {
                        "type": "string",
                        "description": "Template ID to apply (optional)",
                    },
                    "manual-tags": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Tags to apply (without # prefix)",
                    },
                    "fields": {
                        "type": "object",
                        "description": (
                            "Template field values as {field-id: {id: field-id, value: string}}. "
                            "Required when using a template."
                        ),
                    },
                    "review-reverse": {
                        "type": "boolean",
                        "description": "Also review the card in reverse (back → front)",
                    },
                    "archived": {
                        "type": "boolean",
                        "description": "Archive this card (exclude from review queue)",
                    },
                    "pos": {
                        "type": "string",
                        "description": "Lexicographic sort position",
                    },
                },
                "required": ["content", "deck-id"],
            },
        ),
        types.Tool(
            name="mochi_get_card",
            description="Retrieve a single card by ID",
            inputSchema={
                "type": "object",
                "properties": {
                    "card-id": {"type": "string", "description": "Card ID"}
                },
                "required": ["card-id"],
            },
        ),
        types.Tool(
            name="mochi_update_card",
            description="Update a card's content, tags, deck, template fields, or settings",
            inputSchema={
                "type": "object",
                "properties": {
                    "card-id": {"type": "string", "description": "Card ID to update"},
                    "content": {"type": "string", "description": "New Markdown content"},
                    "deck-id": {"type": "string", "description": "Move to a different deck"},
                    "template-id": {"type": "string", "description": "Apply/change template"},
                    "manual-tags": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Replace all manual tags",
                    },
                    "fields": {
                        "type": "object",
                        "description": "Template field values as {field-id: {id: field-id, value: string}}",
                    },
                    "review-reverse": {"type": "boolean"},
                    "archived": {"type": "boolean"},
                    "pos": {"type": "string"},
                },
                "required": ["card-id"],
            },
        ),
        types.Tool(
            name="mochi_delete_card",
            description="Permanently delete a card",
            inputSchema={
                "type": "object",
                "properties": {
                    "card-id": {"type": "string", "description": "Card ID to delete"}
                },
                "required": ["card-id"],
            },
        ),
        # ── Decks ─────────────────────────────────────────────────────────────
        types.Tool(
            name="mochi_list_decks",
            description="List all decks (returns full hierarchy)",
            inputSchema={"type": "object", "properties": {}, "required": []},
        ),
        types.Tool(
            name="mochi_create_deck",
            description="Create a new deck",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "Deck name"},
                    "parent-id": {
                        "type": "string",
                        "description": "Parent deck ID to nest under",
                    },
                    "sort": {"type": "integer", "description": "Numeric sort order"},
                    "sort-by": {
                        "type": "string",
                        "description": "Field to sort cards by",
                    },
                    "sort-by-direction": {
                        "type": "boolean",
                        "description": "Reverse sort direction",
                    },
                    "cards-view": {
                        "type": "string",
                        "enum": ["list", "grid", "note", "column"],
                        "description": "Default card layout",
                    },
                    "show-sides": {
                        "type": "boolean",
                        "description": "Show all card sides in browse view",
                    },
                    "review-reverse": {
                        "type": "boolean",
                        "description": "Review cards in reverse for the whole deck",
                    },
                    "archived": {
                        "type": "boolean",
                        "description": "Archive deck (exclude from review)",
                    },
                },
                "required": ["name"],
            },
        ),
        types.Tool(
            name="mochi_get_deck",
            description="Retrieve a single deck by ID",
            inputSchema={
                "type": "object",
                "properties": {
                    "deck-id": {"type": "string", "description": "Deck ID"}
                },
                "required": ["deck-id"],
            },
        ),
        types.Tool(
            name="mochi_update_deck",
            description="Update deck name, parent, sort order, view settings, or archive status",
            inputSchema={
                "type": "object",
                "properties": {
                    "deck-id": {"type": "string", "description": "Deck ID to update"},
                    "name": {"type": "string"},
                    "parent-id": {"type": "string"},
                    "sort": {"type": "integer"},
                    "sort-by": {"type": "string"},
                    "sort-by-direction": {"type": "boolean"},
                    "cards-view": {
                        "type": "string",
                        "enum": ["list", "grid", "note", "column"],
                    },
                    "show-sides": {"type": "boolean"},
                    "review-reverse": {"type": "boolean"},
                    "archived": {"type": "boolean"},
                },
                "required": ["deck-id"],
            },
        ),
        types.Tool(
            name="mochi_delete_deck",
            description="Permanently delete a deck and all its cards",
            inputSchema={
                "type": "object",
                "properties": {
                    "deck-id": {"type": "string", "description": "Deck ID to delete"}
                },
                "required": ["deck-id"],
            },
        ),
        # ── Templates ─────────────────────────────────────────────────────────
        types.Tool(
            name="mochi_list_templates",
            description="List all card templates",
            inputSchema={"type": "object", "properties": {}, "required": []},
        ),
        types.Tool(
            name="mochi_create_template",
            description=(
                "Create a card template. Use '<< Field name >>' placeholders in content. "
                "Fields define the structured inputs shown when creating cards."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Template name (1-64 characters)",
                    },
                    "content": {
                        "type": "string",
                        "description": (
                            "Markdown template body. Reference fields with '<< Field name >>'. "
                            "Use '---' to separate front/back."
                        ),
                    },
                    "fields": {
                        "type": "object",
                        "description": (
                            "Field definitions as {field-id: {id, name, pos, type, content, options}}. "
                            "Types: text, boolean, number, draw, ai, speech, image."
                        ),
                    },
                    "pos": {"type": "string", "description": "Lexicographic sort position"},
                },
                "required": ["name", "content", "fields"],
            },
        ),
        types.Tool(
            name="mochi_get_template",
            description="Retrieve a single template by ID",
            inputSchema={
                "type": "object",
                "properties": {
                    "template-id": {"type": "string", "description": "Template ID"}
                },
                "required": ["template-id"],
            },
        ),
        # ── Due cards ─────────────────────────────────────────────────────────
        types.Tool(
            name="mochi_list_due",
            description=(
                "List cards due for review. Optionally filter by deck and/or date. "
                "Date defaults to today if omitted."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "deck-id": {
                        "type": "string",
                        "description": "Limit due cards to this deck",
                    },
                    "date": {
                        "type": "string",
                        "description": "ISO 8601 date (e.g. '2026-04-29'). Defaults to today.",
                    },
                    "limit": {"type": "integer", "description": "Max results"},
                    "bookmark": {"type": "string", "description": "Pagination cursor"},
                },
                "required": [],
            },
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    try:
        match name:
            # ── Cards ─────────────────────────────────────────────────────────
            case "mochi_list_cards":
                params = {k: v for k, v in arguments.items() if v is not None}
                return ok(await mochi_request("GET", "/cards", params=params or None))

            case "mochi_create_card":
                return ok(await mochi_request("POST", "/cards", _remap(arguments)))

            case "mochi_get_card":
                card_id = arguments["card-id"]
                return ok(await mochi_request("GET", f"/cards/{card_id}"))

            case "mochi_update_card":
                card_id = arguments.pop("card-id")
                return ok(await mochi_request("POST", f"/cards/{card_id}", _remap(arguments)))

            case "mochi_delete_card":
                card_id = arguments["card-id"]
                return ok(await mochi_request("DELETE", f"/cards/{card_id}"))

            # ── Decks ─────────────────────────────────────────────────────────
            case "mochi_list_decks":
                return ok(await mochi_request("GET", "/decks"))

            case "mochi_create_deck":
                return ok(await mochi_request("POST", "/decks", _remap(arguments)))

            case "mochi_get_deck":
                deck_id = arguments["deck-id"]
                return ok(await mochi_request("GET", f"/decks/{deck_id}"))

            case "mochi_update_deck":
                deck_id = arguments.pop("deck-id")
                return ok(await mochi_request("POST", f"/decks/{deck_id}", _remap(arguments)))

            case "mochi_delete_deck":
                deck_id = arguments["deck-id"]
                return ok(await mochi_request("DELETE", f"/decks/{deck_id}"))

            # ── Templates ─────────────────────────────────────────────────────
            case "mochi_list_templates":
                return ok(await mochi_request("GET", "/templates"))

            case "mochi_create_template":
                return ok(await mochi_request("POST", "/templates", arguments))

            case "mochi_get_template":
                template_id = arguments["template-id"]
                return ok(await mochi_request("GET", f"/templates/{template_id}"))

            # ── Due ───────────────────────────────────────────────────────────
            case "mochi_list_due":
                deck_id = arguments.pop("deck-id", None)
                params = {k: v for k, v in arguments.items() if v is not None}
                path = f"/due/{deck_id}" if deck_id else "/due"
                return ok(await mochi_request("GET", path, params=params or None))

            case _:
                return err(f"Unknown tool: {name}")

    except httpx.HTTPStatusError as e:
        body = e.response.text
        return err(f"HTTP {e.response.status_code}: {body}")
    except httpx.ConnectError:
        return err("Cannot connect to Mochi Cards API — check your internet connection")
    except httpx.TimeoutException:
        return err("Request to Mochi Cards API timed out")
    except Exception as e:
        return err(str(e))


async def main():
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(main())
