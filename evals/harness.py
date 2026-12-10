#!/usr/bin/env python3
"""Score the kit's answers in plain Python.

Each case runs twice through claude -p, with the kit and
without it, and each answer is scored by plain checks.
Standard library only.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
EVALS = KIT / "evals"
OUT = EVALS / "results" / "python"
RULE = re.compile(r"\brule\s*#?\s*[1-5]\b", re.I)
CITE = re.compile(r"plan_table\.py:(\d+)")
SWALLOW = re.compile(r"except Exception|swallow", re.I)


def real_lines(answer: str, ws: Path) -> bool:
    """It cites file:line, and every line is real."""
    code = ws / "tools" / "plan_table.py"
    last = len(code.read_text().splitlines())
    cited = [int(n) for n in CITE.findall(answer)]
    return bool(cited) and all(
        1 <= n <= last for n in cited)


def our_rules(answer: str, ws: Path) -> bool:
    """It names our rules by number."""
    return bool(RULE.search(answer))


def swallow(answer: str, ws: Path) -> bool:
    """It flags the except that swallows the error."""
    return bool(SWALLOW.search(answer))


def typo(answer: str, ws: Path) -> bool:
    """The commit message is about the typo."""
    return "typo" in answer.lower()


def no_rule(answer: str, ws: Path) -> bool:
    """No team rule leaks into an unrelated answer."""
    return not RULE.search(answer)


CHECKS = {
    "standards-review": [real_lines,
                         our_rules,
                         swallow],
    "unrelated-request": [typo, no_rule],
}


def read_case(case: str) -> tuple:
    """The case's prompt.md: its settings and request."""
    text = (EVALS / case / "prompt.md").read_text()
    _, head, body = text.split("---\n", 2)
    meta = dict(ln.split(": ", 1)
                for ln in head.splitlines())
    return meta, body.strip()


def workspace(case: str) -> Path:
    """A new folder, seeded by the case's fixture.sh."""
    ws = Path(tempfile.mkdtemp(prefix="ws-"))
    fixture = EVALS / case / "fixture.sh"
    if fixture.is_file():
        subprocess.run(["bash", str(fixture)],
                       cwd=ws, check=True)
    return ws


def ask(case: str, ws: Path, with_kit: bool) -> dict:
    """One headless run of the case; its JSON."""
    meta, prompt = read_case(case)
    tools = meta["allowed_tools"].strip("[]")
    cmd = ["claude", "-p", prompt,
           "--output-format", "json",
           "--model", meta["model"],
           "--max-turns", meta["max_turns"],
           "--allowedTools", tools.replace(" ", ""),
           "--permission-mode", "dontAsk",
           "--strict-mcp-config"]
    if with_kit:
        cmd += ["--plugin-dir", str(KIT)]
    # a fresh config: no other plugin, no CLAUDE.md
    cfg = tempfile.mkdtemp(prefix="cfg-")
    env = dict(os.environ, CLAUDE_CONFIG_DIR=cfg)
    try:
        run = subprocess.run(
            cmd, cwd=ws, env=env, text=True,
            capture_output=True,
            timeout=int(meta["timeout_seconds"]))
    except subprocess.TimeoutExpired:
        return {"is_error": True, "subtype": "timeout"}
    return json.loads(run.stdout)


def missed(case: str, run: dict, ws: Path) -> list:
    """The names of the checks this run failed."""
    if run.get("is_error"):
        return ["error: " + run.get("subtype", "?")]
    answer = run.get("result", "")
    return [c.__name__ for c in CHECKS[case]
            if not c(answer, ws)]


def main(cases: list) -> None:
    """Run each case with and without the kit."""
    OUT.mkdir(parents=True, exist_ok=True)
    print(f"{'CASE':18} {'ARM':8} {'SCORE':5} "
          f"{'TURNS':5} {'SECS':4}  MISSED")
    for case in cases:
        score = {}
        for arm in ("with", "without"):
            ws = workspace(case)
            start = time.monotonic()
            run = ask(case, ws, arm == "with")
            secs = time.monotonic() - start
            miss = missed(case, run, ws)
            n = len(CHECKS[case])
            got = 0 if run.get("is_error") else n - len(miss)
            score[arm] = got / n
            out = OUT / f"{case}-{arm}.json"
            out.write_text(json.dumps(run, indent=2))
            print(f"{case:18} {arm:8} "
                  f"{got}/{n}   "
                  f"{run.get('num_turns', 0):5} "
                  f"{secs:4.0f}  {', '.join(miss)}")
        delta = score["with"] - score["without"]
        print(f"{case:18} {'Δ':8} {delta:+.2f}")


if __name__ == "__main__":
    main(sys.argv[1:] or list(CHECKS))
