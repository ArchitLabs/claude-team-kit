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
