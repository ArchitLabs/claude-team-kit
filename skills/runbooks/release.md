# Release

A release of the team kit is a version bump, release notes and a tag.

1. Check the tree is clean: `git status --short` prints nothing. Stop if it prints anything.
2. Run the tests: `python3 -m unittest discover -s tests -v`. Stop if one fails.
3. Bump `version` in `.claude-plugin/plugin.json`: the minor number for a new part, the patch number for a fix.
4. Write the release notes with `/release-notes`.
5. Commit the bump as `release: <version>`, then tag it: `git tag -a v<version>` with the notes as its message.
6. Show the engineer the push, `git push origin main v<version>`. They run it (rule 1).

If the release breaks something, use [rollback.md](rollback.md).
