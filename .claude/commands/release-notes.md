---
description: Write release notes for the kit from the commits since the last tag
---
Write release notes for this repository.

1. Find the last tag with `git describe --tags --abbrev=0`.
2. List the commits since it with `git log --oneline <tag>..HEAD`.
3. Group them under "Added", "Changed" and "Fixed", one plain sentence each.

Print the notes. Change no files.
