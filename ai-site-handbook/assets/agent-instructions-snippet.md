# Snippet For The Agent's Instruction File

Paste this into the file your agent reads at the start of every session (for example `AGENTS.md`,
`CLAUDE.md` or the system prompt of a dedicated site agent). Change the path.

```markdown
## Site Handbook

This site has a handbook at `[docs/handbook/]`. It is the memory between sessions.

Before any change:
1. Read `00-START-HERE.md`, `01-decisions-and-rules.md` and `06-open-items.md`.
2. Open the runbook for the task in `07-runbooks.md` and follow it.

While working:
- When the owner decides something, write it into `01-decisions-and-rules.md` in the same
  session, in their words, with today's date.
- Change the repository, never the server.
- Never write a secret value into any file. Names only.

Before ending:
- Verify the live result after every deploy.
- Report what was not verified.
- Update `06-open-items.md` and add a session log entry.

If the handbook and the live system disagree, stop and tell the owner.
```
