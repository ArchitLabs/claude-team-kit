---
name: changelog
description: Draft the CHANGELOG.md entry for a release. Use when cutting a release, after the version bump.
---
Draft the entry for the version in `.claude-plugin/plugin.json`, for the people who install the plugin.

1. Find the last release tag: `git describe --tags --match '*--v*' --abbrev=0`.
2. List the commits since it: `git log --oneline <tag>..HEAD`.
3. Group them under "Added", "Changed" and "Fixed", one plain sentence each.
4. Show the entry, headed `## <version>`, and wait for the engineer's yes before you add it to the top of `CHANGELOG.md`.

The release around it is team-kit's release runbook: `/team-kit:runbooks release`.
