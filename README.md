# claude-team-kit

Our engineering team's shared Claude Code setup, packaged as one plugin that every engineer installs.

The plugin is called `team-kit`. The repository is `claude-team-kit`, but a plugin name may not start with
`claude-`: `claude plugin validate` refuses it, so a plugin cannot pass as one of Anthropic's own.

It is built one part at a time. Today it holds two skills, one agent and one command-line tool; the plan below says
what comes next.

## What is in it

```text
claude-team-kit/
├── .claude-plugin/
│   └── plugin.json          the manifest: the plugin's name, version and description
├── skills/
│   ├── kit-status/
│   │   └── SKILL.md         /team-kit:kit-status, what the kit holds and what is still TODO
│   └── standards/
│       └── SKILL.md         our coding standards; `paths` names the files that activate it
├── agents/
│   └── plan-checker.md      team-kit:plan-checker, checks a proposed part against the plan
├── bin/
│   └── kit-status           a tool on the PATH of Claude's shell while the plugin is enabled
├── tools/
│   └── plan_table.py        lists the plan's TODO rows; not part of the plugin
├── LICENSE                  MIT
└── .claude/
    └── commands/
        └── release-notes.md this repository's own command, from before it was a plugin
```

Only `plugin.json` goes inside `.claude-plugin/`. Every other part sits at the plugin root.

## Try it

```bash
claude plugin validate .
claude --plugin-dir .
```

Then, in the session:

```text
/team-kit:kit-status
Review tools/plan_table.py before I commit it. Fix what you find, then run it.
```

After you edit the plugin's files in a running session, run `/reload-plugins`.

## Our coding standards

`skills/standards/SKILL.md` holds the rules our team keeps repeating in code review. It is reference content: Claude
applies it to the code in front of it.

- **When it loads.** `paths` lists the files that activate it (`**/*.py`, `**/*.ts`, `**/*.sh`), relative to the
  folder the session starts in. In our own try (Claude Code 2.1.332, `claude --plugin-dir .`), Claude listed
  `team-kit:standards` among its skills before it had read any file. Reading `tools/plan_table.py` did not load the
  skill; asking for a review of that file did.
- **How it is written.** The first line says what to do. The rules are a numbered list inside `<rules>` tags, so a
  review can cite them by number. One `<example>` shows a before and an after, and `<output_format>` says what a review
  looks like. The body stays short: once a skill loads, every line of it stays in the conversation.
- **What it is not.** A rule that must hold every time, such as running the tests before the work is called done, is a
  hook (row 5), not a line in this skill.

`tools/plan_table.py` was written before the standards existed. It is the first code they review.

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

Checked against the docs. Row 5 was a skill in the first draft; it is a hook.

| # | What we keep repeating | Becomes | Why | Status |
|---|---|---|---|---|
| 1 | Our coding standards, whenever Claude writes or reviews code | Skill: `skills/standards` | Reference material Claude loads when it is relevant, not on every turn | done |
| 2 | Release, rollback and on-call handoff steps | Skills: `skills/runbooks/*` | A procedure we paste in for the third time | TODO |
| 3 | Reviewing a change for standards, tests and security | Subagents: `agents/reviewer-*` | Their own context; the one who wrote the change is not the one who checks it | TODO |
| 4 | Never write to protected paths, never commit a secret, never run a dangerous command | Hooks: `hooks/hooks.json` | It must happen every time, without asking | TODO |
| 5 | Run the tests before Claude says the work is done | Hook: `hooks/hooks.json` | A rule that must hold every time is a hook, not a skill: a skill runs only when it is used | TODO |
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
- Create a plugin: https://code.claude.com/docs/en/plugins/create
- Plugin components: https://code.claude.com/docs/en/plugins/components
- Skills: https://code.claude.com/docs/en/skills
- Prompting best practices: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
- Plugin manifest reference: https://code.claude.com/docs/en/plugins/manifest-reference
- Plugin commands reference: https://code.claude.com/docs/en/plugins/cli-reference
- Doctolib case study: https://claude.com/customers/doctolib
