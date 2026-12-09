---
name: runbooks
description: Our team's runbooks for a release, a rollback and an on-call handoff. Use when someone is cutting a release, rolling one back, or handing over or taking over on-call.
argument-hint: "[release|rollback|handoff] [details]"
---
Follow the one runbook the task needs, step by step. Read only that runbook's file.

| Task | Runbook |
|---|---|
| Cut a release | [release.md](release.md) |
| Roll back a release | [rollback.md](rollback.md) |
| Hand over or take over on-call | [oncall-handoff.md](oncall-handoff.md) |

<rules>
1. Run a step that reaches outside this repository, such as a push or a deploy, only after the engineer says yes in this conversation.
2. Say which step you are on. Stop at the first step that fails, and say why.
3. End with what you did and what is left for the engineer.
</rules>
