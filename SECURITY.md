# Review this kit before you install it

A plugin you install runs with your user privileges. This is
how our team reviews `team-kit`, and any plugin we add, before
anyone installs it. It follows the docs' "Review a plugin
before you install".

## What each part can do

- **Hooks**, `hooks/hooks.json`: four safety hooks. Each runs
  `python3` on a script in `scripts/`, before a tool call or
  when Claude stops. Read the command each hook runs.
- **A mod**, `hooks/kit-pane.js`: runs JavaScript inside
  Claude Code with your permissions. Read the whole file.
- **An MCP server**, `mcp/.mcp.json`: `tickets`, a stdio
  server that Claude Code starts as a process, with your
  token from `userConfig`. Read its command and its script.
- **`bin/`**: `kit-status` and `runbook-link`, on the PATH of
  Claude's Bash tool while the plugin is enabled. Read every
  file in it.
- **Skills and agents**: 3 skills and 4 agents. They enter
  Claude's context as instructions. Read each one.
- **Updates**: with auto-update on, the files you reviewed
  can change on disk. See the pin below.

`plugins/release-notes/` is a second plugin. Review it on its
own, with the same steps.

Hooks, monitors, MCP servers and LSP servers run outside the
sandbox. Permission rules apply to Claude's tool calls: a call
to a plugin's MCP tool, or a Bash command that runs a file
from `bin/`.

MCP servers need one more check. From the docs' MCP page:
"Verify you trust each server before connecting it.
Servers that fetch external content can expose you to
prompt injection risk."

## The checklist

1. Where it comes from: `claude plugin marketplace list`
   prints the source of each marketplace.
2. What it declares: in a session, run `/plugin`, select the
   plugin and read **Will install**.
3. What it runs: read `hooks/hooks.json`, the mod,
   `mcp/.mcp.json` and every file in `bin/`.
4. What Claude Code finds in it, without starting a session:
   `claude --plugin-dir . plugin details team-kit`.
5. Pin the commit you reviewed, and allow only the
   marketplaces you trust.

## Pin the commit you reviewed

`channels/stable.json` installs whatever the `stable` branch
holds. An entry that also names a commit installs only that
commit: when `ref` and `sha` are both set, Claude Code checks
out `sha`. This entry pins 0.12.0, the release we reviewed.

```json
{
  "name": "team-kit",
  "source": {
    "source": "github",
    "repo": "ArchitLabs/claude-team-kit",
    "ref": "team-kit--v0.12.0",
    "sha": "f99de22398546cf69b87b65be667f2b7ebdceb0e"
  }
}
```

## Allow only the marketplaces we trust

An administrator sets this in managed settings, which users
can't override. It is not a file in this repository.

```json
{
  "strictKnownMarketplaces": [
    {
      "source": "github",
      "repo": "anthropics/claude-plugins-official"
    },
    { "source": "github", "repo": "ArchitLabs/*" },
    { "source": "skills-dir" }
  ],
  "disableSideloadFlags": true
}
```

The allowlist matches where a marketplace comes from, not the
plugins inside it, and it does not cover `--plugin-dir`:
`disableSideloadFlags` does. Our two channels are added from
URLs: to allow them too, add a `url` entry for each, with the
exact URL it was added from. On a machine with this policy,
install the kit from a marketplace, not with "Try it".

## Why we review: three cases from 2026

None of these was a Claude Code plugin. Each is the same
decision: what runs when you install it.

- **Skills that asked for a "prerequisite"** (Koi Security,
  1 Feb 2026). An audit of the 2,857 skills on ClawHub,
  OpenClaw's skill marketplace, found 341 malicious ones;
  335 told the user to install a fake prerequisite first.
  Step 3 reads what a part asks you to run.
  https://www.paloaltonetworks.com/blog/security-operations/clawhavoc-ai-agent-skills-poisoning/
- **An extension with a borrowed name** (Aikido,
  27 Jan 2026). "ClawdBot Agent" on the VS Code Marketplace
  claimed the name of a tool that had no extension, and ran
  its payload every time VS Code started.
  Step 1 checks the source, not the name.
  https://www.aikido.dev/blog/fake-clawdbot-vscode-extension-malware
- **A modified update** (Cursor, 29 Oct 2026). A version of
  the Claude Code extension that Anthropic did not build was
  in Cursor's extension marketplace for part of a day.
  A pin keeps an update from changing what you reviewed.
  https://cursor.com/blog/claude-code-extension-security-notice

## Sources

- Plugin security and trust:
  https://code.claude.com/docs/en/plugins/security
- Manage plugins for your organization:
  https://code.claude.com/docs/en/plugins/org
- Marketplace reference (`ref` and `sha`):
  https://code.claude.com/docs/en/plugins/marketplace-reference
- MCP: https://code.claude.com/docs/en/mcp
