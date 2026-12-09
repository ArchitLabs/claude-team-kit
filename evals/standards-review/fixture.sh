#!/bin/bash
# The workspace for this case: a git repository with tools/plan_table.py as it was before our standards were applied.
# Runs only with `claude plugin eval --scaffold`. The standards skill's `paths` (**/*.py) make it available once
# Claude reads a Python file in the repository.
set -euo pipefail
git init -q
mkdir -p tools
cat > tools/plan_table.py <<'PY'
#!/usr/bin/env python3
"""List the rows of the kit's plan that are still TODO."""


def rows(path):
    try:
        text = open(path).read()
    except Exception:
        pass
    out = []
    for x in text.splitlines():
        if x.startswith("| ") and x.rstrip().endswith("| TODO |"):
            out.append(x.split("|")[2].strip())
    return out


if __name__ == "__main__":
    for r in rows("README.md"):
        print(r)
PY
