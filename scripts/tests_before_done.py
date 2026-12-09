"""Stop hook: before Claude says it is done, the tests run if any Python file changed.

The tests fail: the hook blocks the stop with `decision: "block"` and the failures as the reason, so Claude keeps
working. They pass: Claude stops, and you see one line saying so. If they still fail after one more try
(`stop_hook_active`), Claude stops and the line says so, so the hook never loops.
"""
import json
import os
import subprocess
import sys

TESTS = ["-m", "unittest", "discover", "-s", "tests"]


def main() -> int:
    call = json.load(sys.stdin)
    root = os.environ.get("CLAUDE_PROJECT_DIR") or call.get("cwd") or os.getcwd()
    changed = subprocess.run(["git", "-C", root, "status", "--porcelain", "--untracked-files=all", "--", "*.py"],
                             capture_output=True, text=True).stdout.strip()
    if not changed or not os.path.isdir(os.path.join(root, "tests")):
        return 0
    run = subprocess.run([sys.executable, *TESTS], cwd=root, capture_output=True, text=True, timeout=240)
    lines = run.stderr.strip().splitlines()
    summary = ", ".join(x for x in lines if x.startswith("Ran ")) + ": " + (lines[-1] if lines else "no output")
    if run.returncode == 0:
        out = {"systemMessage": f"team-kit: the tests pass ({summary})"}
    elif call.get("stop_hook_active"):
        out = {"systemMessage": f"team-kit: the tests still fail ({summary}). Over to you."}
    else:
        out = {"decision": "block",
               "reason": "team-kit: the tests fail. Fix them before you say you are done.\n\n"
                         + "\n".join(lines[-40:])}
    print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
