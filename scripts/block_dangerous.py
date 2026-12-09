"""PreToolUse hook (Bash): Claude does not run the commands our team never runs by accident.

Claude Code sends the tool call as JSON on stdin. Exit 2 blocks the call, and Claude reads stderr as the reason.
"""
from __future__ import annotations

import json
import re
import shlex
import sys

PIPE_TO_SHELL = re.compile(r"\b(?:curl|wget)\b[^|;&]*\|\s*(?:sudo\s+)?(?:ba|z)?sh\b")


def flags(words: list[str]) -> str:
    """Every single-letter flag in a command, run together: `rm -r -f x` and `rm -rf x` both give "rf"."""
    return "".join(w[1:] for w in words if w.startswith("-") and not w.startswith("--"))


def danger(words: list[str]) -> str | None:
    """What is dangerous about one simple command, or None."""
    if words[:1] == ["sudo"]:
        words = words[1:]
    if not words:
        return None
    cmd, short, rest = words[0], flags(words), set(words[1:])
    if cmd == "rm" and ("r" in short.lower() or "--recursive" in rest) and ("f" in short or "--force" in rest):
        return "rm -rf: a recursive, forced delete has no undo"
    if cmd == "git" and "push" in rest and ("--force" in rest or "-f" in rest):
        return "git push --force: it rewrites history other people have pulled"
    if cmd == "git" and "reset" in rest and "--hard" in rest:
        return "git reset --hard: it throws away uncommitted work"
    if cmd == "chmod" and "777" in rest and ("R" in short or "--recursive" in rest):
        return "chmod -R 777: it opens every file to every user"
    return None


def main() -> int:
    command = (json.load(sys.stdin).get("tool_input") or {}).get("command", "")
    found = ["curl | sh: it runs a script from the internet without reading it"] if PIPE_TO_SHELL.search(command) else []
    for part in re.split(r"&&|\|\||[;|\n]", command):
        try:
            words = shlex.split(part)
        except ValueError:
            words = part.split()
        found += [d for d in [danger(words)] if d]
    if not found:
        return 0
    print(f"team-kit: blocked {found[0]}.\n"
          "Don't run it another way. If it is really needed, tell the user the command and let them run it.",
          file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
