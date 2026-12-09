"""PreToolUse hook (Bash, `if: Bash(git commit *)`): a commit never carries a secret.

Before `git commit` runs, it reads every change the commit could take (staged, unstaged, and new files) and blocks
the commit if a line looks like a key. Exit 2 blocks the call, and Claude reads stderr as the reason.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys

KEY_SHAPES = [
    ("an AWS access key ID", re.compile(r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b")),
    ("a GitHub token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36}\b")),
    ("a private key", re.compile(r"-{5}BEGIN [A-Z ]*PRIVATE KEY-{5}")),
]


def git(root: str, *args: str) -> str:
    return subprocess.run(["git", "-C", root, *args], capture_output=True, text=True).stdout


def added_lines(root: str):
    """(file, line number, text) for every line the commit could add."""
    for diff in (git(root, "diff", "--cached", "-U0"), git(root, "diff", "-U0")):
        path, n = None, 0
        for line in diff.splitlines():
            if line.startswith("+++ "):
                path = line[6:] if line.startswith("+++ b/") else None
            elif line.startswith("@@"):
                n = int(re.search(r"\+(\d+)", line).group(1))
            elif line.startswith("+") and path:
                yield path, n, line[1:]
                n += 1
    for path in git(root, "ls-files", "--others", "--exclude-standard").splitlines():
        try:
            with open(os.path.join(root, path), encoding="utf-8") as f:
                for n, text in enumerate(f, 1):
                    yield path, n, text
        except (OSError, UnicodeDecodeError):
            continue


def main() -> int:
    call = json.load(sys.stdin)
    if "commit" not in (call.get("tool_input") or {}).get("command", ""):
        return 0
    root = call.get("cwd") or os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    found = [f"  {path}:{n}  {kind}" for path, n, text in added_lines(root)
             for kind, shape in KEY_SHAPES if shape.search(text)]
    if not found:
        return 0
    print("team-kit: blocked this commit. It would add what looks like a key:\n" + "\n".join(found) + "\n"
          "Keys never go into git: take it out of the change, keep it in your secret store, and read it from the "
          "environment. Don't commit it another way.", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
