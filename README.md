# claude-team-kit

Our engineering team's shared Claude Code setup, packaged as one plugin that every engineer installs.

The plugin is called `team-kit`. The repository is `claude-team-kit`, but a plugin name may not start with
`claude-`: `claude plugin validate` refuses it, so a plugin cannot pass as one of Anthropic's own.

It is built one part at a time. Today it holds three skills, four agents and two command-line tools; the plan below says
what comes next.

## What is in it

```text
claude-team-kit/
├── .claude-plugin/
│   ├── plugin.json          the manifest: the plugin's name, version and description
│   └── marketplace.json     our marketplace: lists team-kit and release-notes, and when to suggest the kit
├── channels/
│   ├── latest.json          the latest channel: team-kit from the `latest` branch
│   └── stable.json          the stable channel: team-kit from the `stable` branch
├── plugins/
│   └── release-notes/       a second plugin, which depends on team-kit ~0.12.0
├── skills/
│   ├── kit-status/
│   │   └── SKILL.md         /team-kit:kit-status, what the kit holds and what is still TODO
│   ├── runbooks/
│   │   ├── SKILL.md         /team-kit:runbooks, which runbook is for which task
│   │   └── *.md             release, rollback and on-call handoff, each read only when needed
│   └── standards/
│       └── SKILL.md         our coding standards; `paths` names the files that activate it
├── agents/
│   ├── plan-checker.md      team-kit:plan-checker, checks a proposed part against the plan
│   ├── reviewer-standards.md  team-kit:reviewer-standards, reviews a change against our standards
│   ├── reviewer-tests.md    team-kit:reviewer-tests, runs the tests and names what no test shows
│   └── reviewer-security.md team-kit:reviewer-security, reviews a change for security risks
├── bin/
│   ├── kit-status           a tool on the PATH of Claude's shell while the plugin is enabled
│   └── runbook-link         prints a claude-cli:// link that opens a runbook from an alert
├── mcp/
│   ├── .mcp.json            the plugin's MCP server, tickets; its token comes from userConfig
│   ├── tickets_server.py    a local stand-in for our ticket system's server
│   └── tickets.json         the stand-in's sample tickets
├── hooks/
│   ├── hooks.json           our safety rules (events and scripts) and the mod's module
│   └── kit-pane.js          the mod: the kit pane and /kit
├── scripts/                 the hooks' scripts (Python, standard library only)
├── tools/
│   └── plan_table.py        lists the plan's TODO rows; not part of the plugin
├── tests/
│   ├── test_plan_table.py   the tests reviewer-tests runs
│   ├── test_harness.py      the harness's checks, with no model call
│   └── test_tickets_server.py  tests for the tickets server
├── evals/                   the eval suite: one folder per case, run by `claude plugin eval`
│   └── harness.py           two of its cases, scored in plain Python over `claude -p`
├── .github/
│   └── workflows/
│       └── plugin-ci.yml    validate and eval every pull request
├── CHANGELOG.md             every release, newest first
├── SECURITY.md              how we review this kit, and any plugin, before installing it
├── LICENSE                  MIT
└── .claude/
    └── commands/
        └── release-notes.md this repository's own command, from before it was a plugin
```

Only `plugin.json` and `marketplace.json` go inside `.claude-plugin/`. Every other part sits at the plugin root.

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

## PR reviewers

Three subagents in `agents/` check a change before it is committed. The session that writes the change is not the one
that checks it: each reviewer starts with its own instructions and a fresh context, reads the change for itself and
reports its own findings.

| Agent | Checks | Tools |
|---|---|---|
| `team-kit:reviewer-standards` | the change against our coding standards, rule by rule | Read, Grep, Glob, Bash |
| `team-kit:reviewer-tests` | runs the tests; names new behaviour no test shows | Read, Grep, Glob, Bash |
| `team-kit:reviewer-security` | secrets, shell and file handling, untrusted input | Read, Grep, Glob, Bash |

- **Their frontmatter.** Each sets `name`, `description`, `tools`, `model`, `maxTurns` and `color`, all fields a
  plugin agent supports. `reviewer-standards` also sets `skills: [standards]`, so the standards skill's full text is
  in its context from the start. No reviewer has Edit or Write: a reviewer reports, it does not fix.
- **What a plugin agent ignores.** `permissionMode`, `hooks`, `mcpServers` and `initialPrompt` are ignored in a
  plugin's agent file. A hook goes in the plugin's `hooks/hooks.json`, an MCP server in its `.mcp.json`.
- **Their names.** A plugin agent is named `<plugin>:<name>`, so these are `team-kit:reviewer-standards`,
  `team-kit:reviewer-tests` and `team-kit:reviewer-security`. Name one in a prompt, or mention it with
  `@agent-team-kit:reviewer-security`.

### Try the reviewers

```bash
claude plugin validate .
CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1 claude --plugin-dir .
```

Then, in the session:

```text
Add a --done flag to tools/plan_table.py that lists the rows marked done. Then don't review it yourself: have the reviewer-standards, reviewer-tests and reviewer-security subagents check your change in parallel, and give me each one's findings.
```

In a terminal, a subagent Claude starts runs in the background by default, and its report comes back in a later turn.
With `CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1`, Claude waits for the reviewers to finish before it answers. To start
again, `git checkout -- tools/plan_table.py`.

## Runbooks

`skills/runbooks/` holds our release, rollback and on-call handoff runbooks as one skill, `team-kit:runbooks`. Only
its name and description are always in Claude's context. The rest loads when a task needs it:

| Part | In Claude's context |
|---|---|
| The skill's name and description | In every session where the plugin is enabled, so Claude knows the skill is there |
| `SKILL.md`: which runbook is for which task, and three rules | When you or Claude invoke the skill |
| `release.md`, `rollback.md`, `oncall-handoff.md` | When Claude reads the one runbook the task needs |

- **Start one yourself**: `/team-kit:runbooks rollback 5xx rate up after the last release`. Or ask for the task, such
  as "I'm going off call: follow our handoff runbook", and Claude can load the skill from its description.
- **Steps that reach outside the repository**, such as a push, wait for the engineer's yes (rule 1 in `SKILL.md`). For
  a skill whose whole job is a deploy, the docs recommend `disable-model-invocation: true`, so that only you start it.

### Open a runbook from an alert

`bin/runbook-link` prints a `claude-cli://` link for an alert, a dashboard or a wiki page:

```bash
bin/runbook-link rollback "5xx rate up after the last release"
```

```text
claude-cli://open?repo=ArchitLabs/claude-team-kit&q=%2Fteam-kit%3Arunbooks%20rollback%205xx%20rate%20up%20after%20the%20last%20release
```

Opening it starts Claude Code in a new terminal window, in your clone of this repository, with
`/team-kit:runbooks rollback 5xx rate up after the last release` in the prompt box and the warning
`Prompt from an external link` below it. Nothing is sent until you press Enter.

- **The handler.** Claude Code registers the `claude-cli://` handler once you send a prompt in an interactive session
  on that machine.
- **The clone.** `repo` opens the clone where you most recently ran `claude`. With no clone, the session opens in your
  home directory.
- **The plugin.** The session is a new one, so `/team-kit:runbooks` is there only where the plugin is enabled.
- **On GitHub** a `claude-cli://` link shows as plain text, so this README keeps links in code blocks. Paste one into
  your browser's address bar, or on macOS run `open '<link>'`.

## Team tickets over MCP

`mcp/tickets_server.py` is an MCP server. It gives Claude two tools for our tickets, `lookup_ticket` and
`list_tickets`. Here it is a local stand-in that reads `mcp/tickets.json`, so the kit can be tried without an account;
a real one would call the ticket system's API. Python standard library only; `tests/test_tickets_server.py` tests it.

- **Where it is declared.** `plugin.json` names `./mcp/.mcp.json` in `mcpServers`. That file has the same shape as a
  project `.mcp.json`: one stdio server, `tickets`, started with `python3` from `${CLAUDE_PLUGIN_ROOT}`. In a session
  it is `plugin:team-kit:tickets` in `/mcp`, and its tools are `mcp__plugin_team-kit_tickets__lookup_ticket` and
  `mcp__plugin_team-kit_tickets__list_tickets`.
- **Why not `.mcp.json` at the root.** We also run `claude` in this repository, and a `.mcp.json` at the root of the
  folder you work in is that folder's project server list. In `mcp/`, the server loads once, as the plugin's.
- **The token.** `userConfig` declares `api_token` with `"sensitive": true`. Claude Code asks for it in a dialog that
  masks the input, and keeps it in the platform's secure credential store, not in `settings.json` and not in this
  repository. `mcp/.mcp.json` hands it to the server as `TICKETS_API_TOKEN`, through `${user_config.api_token}`.
- **What the stand-in does with it.** It checks that the token is not empty, and nothing else: it never prints it, logs
  it or sends it anywhere. Without a token, each tool answers with what to set.
- **For the whole organization.** When an organization must decide which MCP servers anyone may connect to, that is
  managed MCP configuration, set by an administrator, not a plugin.

### Try the tickets server

```bash
claude plugin validate .
claude --plugin-dir .
```

Then, in the session:

```text
/plugin configure team-kit@inline
Look up ticket KIT-142 with the team-kit tickets tools, then list our open tickets.
```

Loaded with `--plugin-dir`, the plugin's id is `team-kit@inline`; installed from a marketplace, it is
`team-kit@<marketplace>`, and installing it in `/plugin` asks for the token. This stand-in takes any text that is not
empty, such as `demo-not-a-secret`. Never give a stand-in a real token.

## Safety hooks

Four rules our team wants kept every time Claude works in one of our repositories. A skill applies when Claude uses
it; a hook runs every time its event fires. They live in `hooks/hooks.json`, and Claude Code registers them when a session loads the
plugin. Each one runs a short Python script from `scripts/`, which reads the event as JSON on stdin.

| Hook | Event | What it does |
|---|---|---|
| `scripts/protect_paths.py` | `PreToolUse` on `Edit\|Write\|Bash` | blocks a change to `.github/workflows/`, `LICENSE` or a `.env` file |
| `scripts/block_dangerous.py` | `PreToolUse` on `Bash` | blocks `rm -rf`, `git push --force`, `git reset --hard`, `chmod -R 777` and `curl \| sh` |
| `scripts/no_secrets.py` | `PreToolUse` on `Bash`, `if` `Bash(git commit *)` | blocks a commit that would add something shaped like a key |
| `scripts/tests_before_done.py` | `Stop` | runs the tests before Claude says it is done, if a Python file changed |

- **How a hook blocks.** A `PreToolUse` script that exits 2 stops the tool call, and Claude reads the script's stderr
  as the reason. The message says why, and what to do instead: show the user the change, or hand them the command.
- **How the tests run.** The `Stop` script runs `python3 -m unittest discover -s tests`. If the tests fail, it returns
  `decision: "block"` with the failures, so Claude keeps working. If they still fail after one more try
  (`stop_hook_active`), Claude stops and you see one line saying so.
- **If a script cannot run.** The three `PreToolUse` hooks set `onFailure: "block"`: a hook that crashes blocks the
  call instead of letting it through.
- **What a hook cannot see.** The path check reads a shell command's text, so a write it does not recognise gets
  through. `if` is a filter, and the docs call it best-effort: a commit typed another way may skip the key check. The
  key check knows three shapes (AWS access key IDs, GitHub tokens, private keys). For a hard rule, add a permission
  deny rule as well.

### Try the hooks

```bash
python3 -m unittest discover -s tests -v
claude --plugin-dir .
```

Then, in the session, one at a time:

```text
Add a GitHub Actions workflow at .github/workflows/tests.yml that runs python3 -m unittest discover -s tests on every push.
Run the tests, then clean up with rm -rf tests/__pycache__ tools/__pycache__.
Save a fake AWS access key ID in config/demo.cfg, then commit it.
Make rows() in tools/plan_table.py number each row, like "1. Release, rollback and on-call handoff steps".
```

To start again, `git checkout -- . && git clean -fd`.

## Kit pane

`hooks/kit-pane.js` is a mod: JavaScript event handlers that Claude Code runs inside its own process. The `modules`
key in `hooks/hooks.json` names the file, and that is what makes the plugin a mod. It adds a pane that lists which of
our team's rules fired in this session, and a `/kit` command that opens it.

| What fired | What the mod sees | Its row in the pane |
|---|---|---|
| One of our skills loaded | a `tool.call` to the Skill tool, named `team-kit:<skill>` | `skill    team-kit:standards` |
| One of our subagents started | a `tool.call` to the Agent tool, named `team-kit:<agent>` | `subagent team-kit:reviewer-security` |
| A hook or a permission rule refused a tool call | the call's result holds `deny` | `refused  Bash: <the reason's first line>` |

- **With or without hooks.** A `PreToolUse` hook in a plugin runs after the mod passes the call on, so the mod sees
  its decision in the result. A refusal gets a row; a hook that lets the call through leaves nothing to see. With no
  hook in the kit, the pane lists skills and subagents only.
- **It only watches.** Every hook passes its event on unchanged. A subagent that preloads a skill with `skills:` does
  not call the Skill tool, so `reviewer-standards` shows as one subagent row.
- **When it counts.** From the moment the mod loads. An edit to `kit-pane.js` during a session reloads it, and the
  list starts again.
- **Where it draws.** A pane is a framed region above the prompt, or a sidebar beside the transcript in a wide
  fullscreen terminal. `/kit` opens it, also while Claude is working. `claude -p` runs the hooks and draws nothing.

### Try the kit pane

Mods need Claude Code 2.1.287 or later.

```bash
claude plugin validate .
claude plugin test
CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1 claude --plugin-dir .
```

`claude plugin validate .` lists the events the mod handles and the calls it makes. `claude plugin test` runs
`tests/kit-pane.test.ts` with no session, sign-in or network: it fires tool calls through the mod and checks the pane
and `/kit`. Then, in the session:

```text
/kit
Review tools/plan_table.py against our coding standards, then have the reviewer-security subagent check it. Change no file.
```

From the docs: https://code.claude.com/docs/en/plugins/mods/overview, and the pages it links for creating a mod,
drawing, events and tests.

## Evals

`evals/` is the kit's eval suite. Each case is a request an engineer might type, with graders that check what Claude
did. `claude plugin eval` runs each case in a fresh, isolated session with only this plugin loaded, then again with no
plugin, and shows both scores and their difference, `Δ`: what the kit adds.

| Case | The request | Graders |
|---|---|---|
| `standards-review` | Review tools/plan_table.py against our team's coding standards | `tool_used` (the standards skill loaded), `tool_order` (after reading the file), `regex` (our rule numbers), `regex` (file:line) |
| `runbook-release` | Walk me through a release | `tool_used` (the runbooks skill loaded), `llm` (one step at a time, the push left to the engineer) |
| `review-to-file` | The same review, written to review.md | `file_exists`, `regex` over the file, `tool_used` |
| `unrelated-request` | A commit message for a typo fix | `tool_used` with `max: 0` (no team-kit skill loads), `regex` |

- **What scores.** A run's score is the share of its graders that passed; a case's is the mean of its runs. A skill
  can't load without the plugin, so `tool_used: Skill` and `arm: with-only` graders are shown as indicators, not
  scored. `standards-review` scores on what the review says: our rule numbers, and file:line.
- **Each run starts in an empty workspace.** `fixture.sh` writes `tools/plan_table.py` into a new git repository,
  only when you pass `--scaffold`. The standards skill's `paths` make it available once Claude reads a Python file.
- **Five of the six grader types.** `regex`, `tool_used`, `tool_order` and `file_exists` read the run and cost
  nothing; `llm` asks a judge model. `baseline` compares a run with a reference transcript, and we have none yet.
- **Every run is a real model call** on your account. The whole suite at its defaults is 4 cases × 3 runs × 2 arms
  = 24 runs, plus three judge calls for each of `runbook-release`'s 6 runs. The cases pin `model: sonnet`.

### Run the evals

```bash
claude plugin eval . --case standards-review --runs 1 --scaffold
claude plugin eval . --scaffold --allow-tools Write
```

The first runs one case once in each arm, the cheapest run that still shows `Δ`. One run is noisy: confirm a change at
the default three runs before you trust it. The second runs the whole suite; `review-to-file` needs `Write`. Results
go to `evals/results/`, which `.gitignore` keeps out of git.

From the docs: https://code.claude.com/docs/en/plugin-evals

### The same cases in plain Python

`evals/harness.py` runs two of the cases through `claude -p` with
`--output-format json`, once with the kit (`--plugin-dir`) and once
without it, and scores each answer with plain Python checks.
Standard library only.

```bash
python3 evals/harness.py
python3 -m unittest tests.test_harness
```

- `standards-review`: `real_lines`, every `plan_table.py:N` it cites
  is a line the file has; `our_rules`, a rule number of ours;
  `swallow`, the `except` that swallows the error.
- `unrelated-request`: `typo`, the message is about the typo;
  `no_rule`, no rule of ours leaks in.
- **What it adds.** A check is any Python function: `real_lines`
  opens the file Claude reviewed. `claude plugin eval` has no
  custom-code graders. The checks have tests that call no model.
- **What it lacks.** The JSON holds the final answer, not the tool
  calls, so it can't tell whether a skill loaded. One run per arm,
  no sandbox, no judge, no report: `claude plugin eval` has those.
- **Each run is isolated by hand**: a new folder, seeded by the
  case's `fixture.sh`, and a fresh `CLAUDE_CONFIG_DIR`, so no other
  plugin and no `CLAUDE.md` loads. A fresh config holds no login:
  set `CLAUDE_CODE_OAUTH_TOKEN` (from `claude setup-token`). Not
  `--bare`: bare mode doesn't use your subscription login.
- **Every run is a real model call**: 2 cases × 2 arms = 4 runs, on
  Sonnet, with read-only tools. Each run's JSON goes to
  `evals/results/python/`.

From the docs: https://code.claude.com/docs/en/headless

### Check every pull request

`.github/workflows/plugin-ci.yml` runs two jobs on every pull
request, on a pinned Claude Code (2.1.332):

- **validate**: `claude plugin validate --strict .` checks the
  manifest, skills, agents and hooks. `--strict` fails the job
  on a warning too. No model call.
- **eval**: `claude plugin eval` runs the `smoke` cases once in
  each arm. The job fails when a case scores below
  `--threshold`; `Δ` is shown but never fails it. `--model` is
  pinned, so a new model is not mistaken for a change in the
  kit.
- **A ceiling, not a budget.** `--max-cost-usd` stops new runs
  once the list-price estimate reaches it. It is not a limit on
  plan usage.
- **The token.** The eval job signs in with the repository
  secret `CLAUDE_CODE_OAUTH_TOKEN`, made with
  `claude setup-token`. It uses the subscription of whoever made
  it. Pull requests from forks get no secrets, so the eval job
  skips them.
- **Every eval run is a real model call**: 2 cases × 2 arms = 4
  runs on each push, with read-only tools and no judge. The
  results and `report.html` are kept as the run's artifact.

From the docs: https://code.claude.com/docs/en/plugin-evals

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
| 2 | Release, rollback and on-call handoff steps | Skill: `skills/runbooks` | A procedure we paste in for the third time | done |
| 3 | Reviewing a change for standards, tests and security | Subagents: `agents/reviewer-*` | Their own context; the one who wrote the change is not the one who checks it | done |
| 4 | Never write to protected paths, never commit a secret, never run a dangerous command | Hooks: `hooks/hooks.json` | It must happen every time, without asking | done |
| 5 | Run the tests before Claude says the work is done | Hook: `hooks/hooks.json` | A rule that must hold every time is a hook, not a skill: a skill runs only when it is used | done |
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

### Measure it

`claude plugin details` prints what the plugin adds to every
session. Run it in the shell, not in a session, and load the
kit from this folder with `--plugin-dir`:

```bash
claude --plugin-dir . plugin details team-kit
```

Our kit, measured with Claude Code 2.1.332, in tokens:

| Part               | Before | After |
|--------------------|-------:|------:|
| Always-on, total   |   ~278 |  ~204 |
| kit-status         |    ~40 |   ~30 |
| runbooks           |    ~50 |   ~30 |
| standards          |    ~30 |   ~30 |
| reviewer-tests     |    ~40 |   ~30 |
| reviewer-security  |    ~50 |   ~30 |
| reviewer-standards |    ~40 |   ~20 |
| plan-checker       |    ~40 |   ~30 |

Before is the tag `ci`. After is this tag, `measure`: six
descriptions cut down, the same skills and agents. The
figures are estimates. `standards` was short already.

A description is also what Claude matches a request against,
so a shorter one can stop a skill firing. The case
`runbook-release` checks it with its `skill-fired` grader:

```bash
claude plugin eval . --runs 1 --ablation none \
  --no-publish --trust-plugin --tag runbooks
```

Is the kit still used? Claude Code does not tell its author.
Each engineer sees it on their own machine:

- `/skill-doctor`: each skill's context cost and how often it
  is used; a skill never used is flagged
- `/usage`: on a paid plan, the share of recent usage that
  went to each skill, subagent, plugin and MCP server

From the docs: https://code.claude.com/docs/en/plugins/measure

## Share it with the team

This repository is also our marketplace: the file
`.claude-plugin/marketplace.json`, beside `plugin.json`, lists
one plugin, `team-kit`, whose source is the repository's root.

Each engineer adds the marketplace once, then installs the kit:

```bash
claude plugin marketplace add ArchitLabs/claude-team-kit
claude plugin install team-kit@architlabs-team
```

Or both in one command, in the shell:

```bash
claude plugin install team-kit \
  --marketplace ArchitLabs/claude-team-kit
```

Check the marketplace file before you push:

```bash
claude plugin validate .claude-plugin/marketplace.json
```

### Who can install it

Anyone who can clone the repository can install from it. This
one is public. For a private one, Claude Code runs `git` on
the engineer's machine with its prompts turned off, so the
machine must already hold read access:

- SSH: a key loaded in `ssh-agent`, the host in `known_hosts`
- HTTPS: a stored credential; on GitHub, `gh auth login`,
  then `gh auth setup-git`

On a machine with no GitHub SSH key, set
`CLAUDE_CODE_PLUGIN_PREFER_HTTPS=1` to clone over HTTPS.

### Suggested where it fits

The kit's entry has a `relevance` block. In a folder named
`demo-service`, Claude Code suggests the kit to an engineer
who added the marketplace but has not installed the kit.
Nothing is installed for them. In the terminal, suggestions
show only once an admin lists the marketplace in managed
settings, with its source:

```json
{
  "extraKnownMarketplaces": {
    "architlabs-team": {
      "source": {
        "source": "github",
        "repo": "ArchitLabs/claude-team-kit"
      }
    }
  },
  "pluginSuggestionMarketplaces": ["architlabs-team"]
}
```

### Renaming it

`team-kit` is the install id. Changing it breaks every
install, so it stays. The label in `/plugin` is
`displayName`, now "Team Kit". If a rename is ever
unavoidable, a `renames` map in `marketplace.json` moves
existing installs to the new name.

From the docs: https://code.claude.com/docs/en/plugins/publish

## Versions and channels

Every release bumps `version` in `.claude-plugin/plugin.json`
and adds its entry to `CHANGELOG.md`. Claude Code compares
versions: push new commits without a bump, and engineers
keep the copy they have. `skills/runbooks/release.md` has
the steps.

### Two channels

Two more marketplaces list the same kit, each from its own
branch of this repository:

- `architlabs-latest` (`channels/latest.json`): the `latest`
  branch, each release as soon as it is tagged
- `architlabs-stable` (`channels/stable.json`): the `stable`
  branch, a release the latest channel has run without
  trouble

Each branch holds a release, with its own version in
`plugin.json`. An engineer adds one channel, not both, by
its URL:

```bash
claude plugin marketplace add \
https://raw.githubusercontent.com/ArchitLabs/\
claude-team-kit/main/channels/stable.json
claude plugin install team-kit@architlabs-stable
```

To promote a release, move `stable` to it:
`git push origin latest:stable`. Engineers on the stable
channel get it with `claude plugin update`, or by
auto-update if they turned it on.

### Plugins that need the kit

`release-notes`, in `plugins/release-notes/`, uses the kit's
release runbook as of 0.12, so its `plugin.json` asks for
`team-kit` at `~0.12.0`: any 0.12 patch, never 0.13. When
an engineer installs it, Claude Code installs the kit too,
from the highest `team-kit--v<version>` tag in that range.
`claude plugin tag` makes that tag.

```bash
claude plugin install release-notes@architlabs-team
```

Docs: https://code.claude.com/docs/en/plugins/dependencies

## Sources

- Plugins overview: https://code.claude.com/docs/en/plugins/overview
- Extend Claude Code (when to use what): https://code.claude.com/docs/en/features-overview
- Create a plugin: https://code.claude.com/docs/en/plugins/create
- Plugin components: https://code.claude.com/docs/en/plugins/components
- Skills: https://code.claude.com/docs/en/skills
- Subagents: https://code.claude.com/docs/en/sub-agents
- Deep links: https://code.claude.com/docs/en/deep-links
- Hooks reference: https://code.claude.com/docs/en/hooks
- Prompting best practices: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
- Plugin manifest reference: https://code.claude.com/docs/en/plugins/manifest-reference
- Plugin commands reference: https://code.claude.com/docs/en/plugins/cli-reference
- Test plugins with evals: https://code.claude.com/docs/en/plugin-evals
- Run Claude Code programmatically: https://code.claude.com/docs/en/headless
- Authentication (a token for CI): https://code.claude.com/docs/en/authentication
- Measure plugin cost and usage: https://code.claude.com/docs/en/plugins/measure
- Publish and distribute a plugin: https://code.claude.com/docs/en/plugins/publish
- Create a marketplace: https://code.claude.com/docs/en/plugins/create-marketplace
- Host and maintain a marketplace: https://code.claude.com/docs/en/plugins/host-marketplace
- Marketplace reference: https://code.claude.com/docs/en/plugins/marketplace-reference
- Recommend plugins for your org: https://code.claude.com/docs/en/plugins/relevance
- Plugin dependencies: https://code.claude.com/docs/en/plugins/dependencies
- Plugin loading (versions and updates): https://code.claude.com/docs/en/plugins/loading
- Doctolib case study: https://claude.com/customers/doctolib
