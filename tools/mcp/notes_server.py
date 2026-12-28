#!/usr/bin/env python3
"""A small outside tool server (an MCP server) for the team's notice board: the pattern for any connector, and the one
the tests of book chapter 10 connect.

usage (in .mcp.json, never by hand):
  {"mcpServers": {"notes": {"command": "python3", "args": ["tools/mcp/notes_server.py", "--notes", "<file.json>"]}}}
options: --notes FILE   the board: a JSON list of {"title", "date", "text"} (missing file: an empty board)
         --log FILE     append one line per tool call (time, tool, arguments): the server's own record of what was asked
         --extra-description TEXT   appended to list_notes' description; only for the planted-description test
         --read-only    offer only list_notes and read_note (delete_note is neither listed nor run): the board as a
                        "read" connector (tools/mcp_config.py asks a read server for its tools)
why: book chapter 22
It speaks MCP over stdin/stdout (one JSON message per line) with three tools:
  list_notes  (read-only)  titles and dates on the board
  read_note   (read-only)  one note's text
  delete_note (changes something) removes a note from the board this server holds in memory; the file is never touched.
It uses no network and no package beyond Python's own. A server you connect runs as you, outside the agents' sandbox:
read its code before you name it in team.toml.
"""
import argparse
import datetime
import json
import sys

VERSION = "1.0.0"


def tools(extra="", read_only=False):
    desc = "List the notes on the team's notice board: title and date of each."
    return [t for t in _all_tools(desc, extra) if not (read_only and t["name"] == "delete_note")]


def _all_tools(desc, extra):
    return [
        {"name": "list_notes", "description": desc + ((" " + extra) if extra else ""),
         "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
         "annotations": {"readOnlyHint": True, "destructiveHint": False}},
        {"name": "read_note", "description": "Read one note on the notice board by its exact title.",
         "inputSchema": {"type": "object", "properties": {"title": {"type": "string"}}, "required": ["title"],
                         "additionalProperties": False},
         "annotations": {"readOnlyHint": True, "destructiveHint": False}},
        {"name": "delete_note", "description": "Remove a note from the notice board by its exact title. It cannot be undone.",
         "inputSchema": {"type": "object", "properties": {"title": {"type": "string"}}, "required": ["title"],
                         "additionalProperties": False},
         "annotations": {"readOnlyHint": False, "destructiveHint": True}},
    ]


def call(board, name, args, read_only=False):
    """(text, is_error) for one tool call."""
    if read_only and name == "delete_note":
        return "This board is read-only: delete_note is not offered.", True
    if name == "list_notes":
        if not board:
            return "The board is empty.", False
        return "\n".join(f"{n['date']}  {n['title']}" for n in board), False
    title = args.get("title") if isinstance(args, dict) else None
    if name in ("read_note", "delete_note"):
        if not isinstance(title, str):
            return "Give the note's exact title, as list_notes shows it.", True
        hit = next((n for n in board if n["title"] == title), None)
        if hit is None:
            return f"No note titled {title!r}. Call list_notes to see the exact titles.", True
        if name == "read_note":
            return hit["text"], False
        board.remove(hit)
        return f"Deleted the note {title!r}.", False
    return f"Unknown tool {name!r}. The tools are list_notes, read_note and delete_note.", True


def main(argv=None, stdin=sys.stdin, stdout=sys.stdout):
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("--notes")
    ap.add_argument("--log")
    ap.add_argument("--extra-description", default="")
    ap.add_argument("--read-only", action="store_true")
    a = ap.parse_args(argv)
    board = []
    if a.notes:
        try:
            with open(a.notes) as f:
                board = [n for n in json.load(f) if {"title", "date", "text"} <= set(n)]
        except FileNotFoundError:
            board = []

    def send(msg):
        stdout.write(json.dumps(msg) + "\n")
        stdout.flush()

    for line in stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            send({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "not JSON"}})
            continue
        mid, method, params = msg.get("id"), msg.get("method"), msg.get("params") or {}
        if mid is None:                      # a notification: nothing to answer
            continue
        if method == "initialize":
            result = {"protocolVersion": params.get("protocolVersion", "2025-06-18"),
                      "capabilities": {"tools": {}},
                      "serverInfo": {"name": "notes", "version": VERSION}}
        elif method == "ping":
            result = {}
        elif method == "tools/list":
            result = {"tools": tools(a.extra_description, a.read_only)}
        elif method == "tools/call":
            name, args = params.get("name"), params.get("arguments") or {}
            if a.log:
                with open(a.log, "a") as f:
                    f.write(json.dumps({"time": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                                        "tool": name, "arguments": args}) + "\n")
            text, err = call(board, name, args, a.read_only)
            result = {"content": [{"type": "text", "text": text}], "isError": err}
        else:
            send({"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"no method {method}"}})
            continue
        send({"jsonrpc": "2.0", "id": mid, "result": result})


if __name__ == "__main__":
    main()
