# Rollback

Put the last good version back first. Find the cause after.

1. Name the bad release and the good one before it: `git tag --list 'v*' --sort=-v:refname | head -2`.
2. List what changed between them: `git log --oneline <good>..<bad>`.
3. Revert on a new branch, never by rewriting main: `git switch -c rollback-<bad> main`, then
   `git revert --no-edit <good>..<bad>`.
4. Run the tests: `python3 -m unittest discover -s tests -v`. Stop if one fails.
5. Show the engineer the push and the pull request to open. They run them (rule 1).
6. Draft the message for the team channel: what was rolled back, why, and the pull request.

## Open this runbook from an alert

An alert can carry a link that opens Claude Code in this repository with the rollback prompt filled in. Nothing is
sent until the engineer presses Enter. Make the link with `bin/runbook-link`:

```bash
bin/runbook-link rollback "5xx rate up after the last release"
```

```text
claude-cli://open?repo=ArchitLabs/claude-team-kit&q=%2Fteam-kit%3Arunbooks%20rollback%205xx%20rate%20up%20after%20the%20last%20release
```
