#!/usr/bin/env python3
"""team-kit's tickets server: a local stand-in for our ticket system, spoken to over MCP's stdio transport.

It gives Claude two tools, `lookup_ticket` and `list_tickets`, over the tickets in mcp/tickets.json, so the kit can be
tried without an account anywhere.

It needs the plugin's `api_token` option. Claude Code keeps that value in secure storage and passes it to this process
as TICKETS_API_TOKEN (see mcp/.mcp.json). A real server would send it to the ticket system's API. This stand-in only
checks that it is not empty: it never prints it, logs it or sends it anywhere.

Python standard library only. The tests: python3 -m unittest discover -s tests -v
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

NAME, VERSION = "team-kit-tickets", "0.1.0"
TICKETS = Path(__file__).resolve().with_name("tickets.json")
TOKEN_VAR = "TICKETS_API_TOKEN"
LATEST = "2025-06-18"
STATUSES = ["open", "in progress", "done"]
NO_TOKEN = ("No API token: the team-kit plugin's api_token option is not set. Set it with /plugin configure, then "
            "start a new session. Claude Code keeps it in secure storage, not in a file.")

TOOLS = [
    {
        "name": "lookup_ticket",
        "title": "Look up a ticket",
        "description": "One ticket from our team's ticket system, by its id (for example KIT-142): its title, status, "
                       "priority, component and summary.",
        "inputSchema": {
            "type": "object",
            "properties": {"id": {"type": "string", "description": "The ticket id, such as KIT-142"}},
            "required": ["id"],
            "additionalProperties": False,
        },
        "annotations": {"readOnlyHint": True, "openWorldHint": False},
    },
    {
        "name": "list_tickets",
        "title": "List tickets",
        "description": "Our team's tickets with one status (open, in progress or done), or all of them. "
                       "Each with its id, priority and title.",
        "inputSchema": {
            "type": "object",
            "properties": {"status": {"type": "string", "enum": STATUSES + ["all"], "default": "open"}},
            "additionalProperties": False,
        },
        "annotations": {"readOnlyHint": True, "openWorldHint": False},
    },
]


def has_token(env=None) -> bool:
    """The token is set: not empty, and not a placeholder Claude Code left unsubstituted. Its value is never read
    further than that."""
    value = (os.environ if env is None else env).get(TOKEN_VAR, "").strip()
    return bool(value) and not value.startswith("${")


def load_tickets(path: Path = TICKETS) -> list[dict]:
    return json.loads(path.read_text(encoding="utf-8"))["tickets"]


def describe(t: dict) -> str:
    return (f"{t['id']} · {t['status']} · {t['priority']} priority\n{t['title']}\nComponent: {t['component']}\n\n"
            f"{t['summary']}")


def lookup_ticket(args: dict, tickets: list[dict]) -> tuple[str, bool]:
    want = str(args.get("id", "")).strip().upper()
    for t in tickets:
        if t["id"] == want:
            return describe(t), False
    return f"No ticket {want or '(no id given)'}. Ids look like KIT-142.", True


def list_tickets(args: dict, tickets: list[dict]) -> tuple[str, bool]:
    status = str(args.get("status") or "open").strip().lower()
    if status not in STATUSES + ["all"]:
        return f"Unknown status {status!r}: use open, in progress, done or all.", True
    rows = [t for t in tickets if status == "all" or t["status"] == status]
    if not rows:
        return f"No {status} tickets.", False
    head = f"{len(rows)} {'' if status == 'all' else status + ' '}tickets:".replace("  ", " ")
    return "\n".join([head] + [f"- {t['id']} ({t['priority']}): {t['title']}" for t in rows]), False


CALLS = {"lookup_ticket": lookup_ticket, "list_tickets": list_tickets}


def call_tool(name: str, args: dict, env=None) -> dict:
    """A tools/call result. Every call checks the token first; the tickets are read on each call."""
    if name not in CALLS:
        return {"content": [{"type": "text", "text": f"No tool {name!r}."}], "isError": True}
    if not has_token(env):
        return {"content": [{"type": "text", "text": NO_TOKEN}], "isError": True}
    text, is_error = CALLS[name](args or {}, load_tickets())
    return {"content": [{"type": "text", "text": text}], "isError": is_error}


def handle(msg: dict, env=None) -> dict | None:
    """One JSON-RPC message in, its response out (None for a notification)."""
    if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0" or not isinstance(msg.get("method"), str):
        return {"jsonrpc": "2.0", "id": msg.get("id") if isinstance(msg, dict) else None,
                "error": {"code": -32600, "message": "Invalid request"}}
    if "id" not in msg:
        return None                                   # notifications/initialized and the like: nothing to answer
    method, params, rid = msg["method"], msg.get("params") or {}, msg["id"]
    if method == "initialize":
        result = {"protocolVersion": params.get("protocolVersion") or LATEST,
                  "capabilities": {"tools": {"listChanged": False}},
                  "serverInfo": {"name": NAME, "version": VERSION},
                  "instructions": "Our team's tickets. Use lookup_ticket for one ticket by id, list_tickets for a "
                                  "status."}
    elif method == "ping":
        result = {}
    elif method == "tools/list":
        result = {"tools": TOOLS}
    elif method == "tools/call":
        result = call_tool(params.get("name", ""), params.get("arguments") or {}, env)
    else:
        return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": f"Method not found: {method}"}}
    return {"jsonrpc": "2.0", "id": rid, "result": result}


def main() -> int:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            out = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}
        else:
            out = handle(msg)
        if out is not None:
            sys.stdout.write(json.dumps(out) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    sys.exit(main())
