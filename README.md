# claude-team-kit

Our engineering team's shared Claude Code setup, packaged as one plugin that every engineer installs.

This repository holds the plan only. Nothing in it loads into Claude Code yet.

## Why a plugin

Skills, subagents, hooks and MCP servers all work on their own, in one project's `.claude/` folder or in your home
folder. That serves one project, or one person. A plugin packages them as one unit, so a second repository, and a new
engineer, get the same setup with one install.

From the docs ("Build your setup over time"):

> A second repository needs the same setup: Package it as a plugin

Doctolib runs its Claude Code rollout this way. From its case study on claude.com: "The platform team maintains a
shared repository of prompts, custom commands, and subagents that every engineer pulls at setup."
This repository is that shared repository, for our team.

## What our team keeps repeating

Draft plan. Check every row against the docs before anything is built.

| # | What we keep repeating | Becomes | Why | Status |
|---|---|---|---|---|
| 1 | Our coding standards, whenever Claude writes or reviews code | Skill: `skills/standards` | Reference material Claude loads when it is relevant, not on every turn | TODO |
| 2 | Release, rollback and on-call handoff steps | Skills: `skills/runbooks/*` | A procedure we paste in for the third time | TODO |
| 3 | Reviewing a change for standards, tests and security | Subagents: `agents/reviewer-*` | Their own context; the one who wrote the change is not the one who checks it | TODO |
| 4 | Never write to protected paths, never commit a secret, never run a dangerous command | Hooks: `hooks/hooks.json` | It must happen every time, without asking | TODO |
| 5 | Run the tests before Claude says the work is done | Skill: `skills/run-tests` | A checklist we keep typing | TODO |
| 6 | Our tickets and our team docs | MCP servers: `.mcp.json` | Data in another system that Claude cannot see | TODO |
| 7 | One project's own rules (its test command, its Python version) | That project's `CLAUDE.md`, not this kit | Always-on context for one repository | stays in each repo |

## When to use what

From the docs ("Match features to your goal"):

| Feature | What it does | When to use it |
|---|---|---|
| CLAUDE.md | Persistent context loaded every conversation | Project conventions, "always do X" rules |
| Skill | Instructions, knowledge, and workflows Claude can use | Reusable content, reference docs, repeatable tasks |
| Subagent | Isolated execution context that returns summarized results | Context isolation, parallel tasks, specialized workers |
| MCP | Connect to external services | External data or actions |
| Hook | Script, HTTP request, MCP tool call, prompt, or subagent triggered by events | Automation that must run on every matching event |
| Plugin | Packages and distributes these features | The same setup in more than one repository |

## What an enabled plugin costs

An enabled plugin is part of every session. The name and description of each skill and agent Claude can invoke on its
own are in Claude's context on every turn; the full text loads only when it is used. So every row above should earn its
place.

## Sources

- Plugins overview: https://code.claude.com/docs/en/plugins/overview
- Extend Claude Code (when to use what): https://code.claude.com/docs/en/features-overview
- Doctolib case study: https://claude.com/customers/doctolib
