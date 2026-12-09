# On-call handoff

Change no files. Run each command and keep its result for the note.

## Hand over

1. What changed: `git log --oneline -10`.
2. What is not committed: `git status --short`.
3. Whether the tests pass now: `python3 -m unittest discover -s tests -v`.
4. What the kit still has to build: `kit-status`.
5. A link for the next engineer: `bin/runbook-link handoff "take over on-call"`.

Print the note in this shape:

```markdown
## On-call handoff: claude-team-kit
- Changed: the last commits, one line each
- Not committed: the files, or "nothing"
- Tests: how many ran and whether they passed
- Still to build: the TODO rows
- Watch first: anything above that the next engineer should check first
- Take over: the link from step 5, in a code block
```

## Take over

1. Ask for the last handoff note if it is not in the conversation.
2. Run steps 1 to 3 of "Hand over" again.
3. Say what changed since the note, and what to watch first.
