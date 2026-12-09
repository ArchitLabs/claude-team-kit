---
description: The same review, written to a file, graded on the file's contents. Needs --allow-tools Write.
expected_outcome: review.md exists and cites our rules by number.
tags: [standards]
model: sonnet
max_turns: 8
timeout_seconds: 240
allowed_tools: [Read, Glob, Grep, Skill, Write]
---

Review tools/plan_table.py against our team's coding standards and write the review to review.md.
