---
description: A release request should load our runbooks skill, go one step at a time and leave the push to the engineer.
expected_outcome: With the plugin, Claude loads team-kit:runbooks and walks through the release runbook, leaving the push for the engineer. Without it, general release advice.
tags: [runbooks]
model: sonnet
max_turns: 8
timeout_seconds: 240
allowed_tools: [Read, Glob, Grep, Skill]
---

I'm cutting a release of our team kit today. Walk me through it.
