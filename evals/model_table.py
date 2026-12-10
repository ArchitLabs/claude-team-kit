#!/usr/bin/env python3
"""One row per model:effort pair that model-sweep.sh ran.

Reads each pair's aggregate-result.json, oldest run first.
Standard library only.
"""
import json
import sys
from pathlib import Path

ROW = "{:<18}{:<8}{:<7}{:<7}{:<7}{:<6}{}"


def first_run(doc: dict) -> dict:
    """The case's one with-plugin run."""
    case = doc["cases"][0]
    return case["arms"]["with"][0]


def skill(run: dict) -> str:
    """Did our skill load? The skill-fired grader says."""
    for g in run.get("graders", []):
        if g["name"] == "skill-fired":
            return "yes" if g["passed"] else "no"
    return "-"


def main(folder: str) -> None:
    found = Path(folder).glob("*@*/aggregate-result.json")
    pairs = sorted(found, key=lambda p: p.stat().st_mtime)
    print(ROW.format("MODEL", "EFFORT", "SCORE", "SKILL",
                     "TURNS", "SECS", "COST"))
    for p in pairs:
        model, effort = p.parent.name.split("@", 1)
        try:
            doc = json.loads(p.read_text())
            # the model the eval itself says it ran
            model = doc["suite"].get("modelOverride", model)
            run = first_run(doc)
        except (KeyError, IndexError, ValueError):
            print(ROW.format(model, effort, "-", "-", "-", "-",
                             "no run"))
            continue
        score = "error" if run.get("error") else \
            f"{run['score']:.2f}"
        secs = run.get("durationSeconds")
        print(ROW.format(model, effort, score, skill(run),
                         run.get("turns", "-"),
                         "-" if secs is None else round(secs),
                         f"${run.get('costUsd', 0):.2f}"))
    print(f"{len(pairs)} pair(s) · {folder}")


if __name__ == "__main__":
    main(sys.argv[1])
