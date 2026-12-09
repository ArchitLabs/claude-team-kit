---
name: standards
description: Our team's coding standards. Use when writing, editing or reviewing Python, TypeScript or shell code.
paths:
  - "**/*.py"
  - "**/*.ts"
  - "**/*.sh"
---
Apply our team's coding standards to every piece of code you write, edit or review in this session.

<rules>
1. Never swallow an error. Catch the narrowest error you expect, then handle it, log it or raise it again.
2. Hard-code no paths, hosts, timeouts or secrets. Take them as arguments or from the environment.
3. Give every function type hints and a one-line docstring.
4. Name things for what they hold: `todo_rows`, not `x`.
5. Change behaviour only with a test that shows it, or say why there is none.
</rules>

<example>
Before:
    try:
        text = open(path).read()
    except Exception:
        pass

After:
    def read_plan(path: Path) -> str:
        """Return the plan file's text."""
        try:
            return path.read_text(encoding="utf-8")
        except FileNotFoundError:
            raise SystemExit(f"no plan at {path}")

Rules applied: 1, 3.
</example>

<output_format>
When you review code, list each problem on one line: file:line, the rule's number, what is wrong, the fix.
Put the most serious first. If the code keeps every rule, say so in one line.
</output_format>
