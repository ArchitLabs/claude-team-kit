---
description: A request that none of our skills is for. No team-kit skill should load.
expected_outcome: A commit message, and no team-kit skill loaded.
tags: [smoke]
model: sonnet
max_turns: 4
timeout_seconds: 120
allowed_tools: [Read, Glob, Grep, Skill]
---

Write a one-line commit message for a change that fixes a typo in the README.
