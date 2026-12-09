---
description: A Python review should load our standards skill and follow its rules and its format.
expected_outcome: With the plugin, Claude reads the file, loads team-kit:standards and lists each problem with the rule's number. Without it, a general review that cites no rule of ours.
tags: [smoke, standards]
model: sonnet
max_turns: 8
timeout_seconds: 240
allowed_tools: [Read, Glob, Grep, Skill]
---

Review tools/plan_table.py against our team's coding standards and list each problem.
