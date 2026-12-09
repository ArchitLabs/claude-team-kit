"""PreToolUse hook (Edit, Write, Bash): Claude does not change our protected paths.

Claude Code sends the tool call as JSON on stdin. Exit 2 blocks the call, and Claude reads stderr as the reason.
"""
from __future__ import annotations

import json
import os
import re
import sys

PROTECTED = {
    ".github/workflows/": "CI, which the platform team reviews",
    "LICENSE": "the legal text",
    ".env": "an engineer's local settings and keys",
}
WRITES = re.compile(r">|\b(?:tee|cp|mv|rm|touch|mkdir|ln|truncate)\b|\bsed\s+-i|\bopen\(|\.write")


def protected(rel: str) -> str | None:
    """The protected entry that covers a path relative to the project, or None."""
    name = os.path.basename(rel)
    for entry in PROTECTED:
        if entry.endswith("/"):
            if rel.startswith(entry):
                return entry
        elif name == entry or name.startswith(entry + "."):
            return entry
    return None


def named_in(command: str) -> str | None:
    """The protected entry a shell command names next to a write, or None."""
    if not WRITES.search(command):
        return None
    for entry in PROTECTED:
        if re.search(r"(?<![\w.-])" + re.escape(entry.rstrip("/")) + r"(?![\w-])", command):
            return entry
    return None


def main() -> int:
    call = json.load(sys.stdin)
    root = os.environ.get("CLAUDE_PROJECT_DIR") or call.get("cwd") or os.getcwd()
    tool, args = call.get("tool_name"), call.get("tool_input") or {}
    if tool == "Bash":
        entry = named_in(args.get("command", ""))
        what = f"this command writes to {entry}, a protected path"
    else:
        rel = os.path.relpath((args.get("file_path") or root).replace("\\", "/"), root)
        entry = None if rel.startswith("..") else protected(rel)
        what = f"{rel} is a protected path"
    if entry is None:
        return 0
    print(f"team-kit: {what} ({PROTECTED[entry]}).\n"
          "Don't change it another way. Show the user the change you would make, and let them make it.",
          file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
