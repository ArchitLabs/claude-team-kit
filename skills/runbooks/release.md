# Release

A release of the team kit is a version bump, a CHANGELOG
entry and a tag, shipped to the latest channel first.

1. Check the tree is clean: `git status --short` prints
   nothing. Stop if it prints anything.
2. Run the tests: `python3 -m unittest discover -s tests -v`.
   Stop if one fails.
3. Bump `version` in `.claude-plugin/plugin.json`: the minor
   number for a new part, the patch number for a fix. Every
   release bumps it: without a bump, engineers keep their
   old copy.
4. Add the version's entry to the top of `CHANGELOG.md`:
   Added, Changed, Fixed, one plain sentence each.
5. Commit both as `release: <version>`, then tag it with
   `claude plugin tag`. It makes `team-kit--v<version>`, the
   tag other plugins' version ranges resolve against.
6. Show the engineer the push to the latest channel,
   `git push origin main main:latest team-kit--v<version>`.
   They run it (rule 1).
7. Promote it to stable only when the engineer says the
   latest channel has run it without trouble:
   `git push origin latest:stable`. They run it (rule 1).

If the release breaks something, use [rollback.md](rollback.md).
