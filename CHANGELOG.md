# Changelog

Every release of `team-kit`, newest first. A release bumps
`version` in `.claude-plugin/plugin.json`: Claude Code gives
an engineer a new copy only when that string changes.
From 0.12.0, each release is tagged `team-kit--v<version>`.

## 0.12.0

- Added: two release channels, `architlabs-latest` and
  `architlabs-stable`, in `channels/`.
- Added: the `release-notes` plugin, which drafts these
  entries. It needs team-kit 0.12 or a later 0.12 patch.
- Changed: the release runbook bumps the version, writes
  this file's entry, tags the release and ships it to the
  latest channel first.

## 0.11.0

- Added: our marketplace, `architlabs-team`, and the kit's
  suggestion in `demo-service`.
- Changed: the kit's label in `/plugin` is "Team Kit".

## 0.10.0

- Changed: shorter skill and agent descriptions, measured
  with `/skill-doctor`.

## 0.9.0

- Added: CI that validates and evals every pull request.

## 0.8.0

- Added: two eval cases scored in Python.

## 0.7.0

- Added: the eval suite, run by `claude plugin eval`.

## 0.6.0

- Added: the mod: the kit pane and `/kit`.

## 0.5.0

- Added: the safety hooks.
- Added: the tickets MCP server. It was committed after
  0.4.0 without a version bump, so a 0.4.0 install never
  got it: 0.5.0 is the first release that carries it.

## 0.4.0

- Added: the release, rollback and on-call runbooks.

## 0.3.0

- Added: the three PR reviewer agents.

## 0.2.0

- Added: our coding standards skill.

## 0.1.0

- Added: the manifest, `kit-status` and the plan checker.
