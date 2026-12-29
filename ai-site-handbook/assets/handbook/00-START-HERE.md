# [Site Name]: Start Here

Last reviewed: [YYYY-MM-DD]

Read this file first, every session. Then read `01-decisions-and-rules.md` and
`06-open-items.md`. Open the other files only when the task needs them. Where this handbook and
anything else disagree (old notes, chat history, your own memory), this handbook wins. Where the
handbook and the live system disagree, stop and tell the owner.

## What This Site Is

[Two or three sentences. What the site is for, who it serves, who owns it and who decides.]

## What Is In This Folder

| File | What it holds | Read when |
|---|---|---|
| `00-START-HERE.md` | This index, where things live, the traps | Every session |
| `01-decisions-and-rules.md` | Owner decisions and standing rules, with dates and reasons | Every session |
| `02-site.md` | Pages, templates, build and deploy facts, languages | Before editing the site |
| `03-servers-and-automations.md` | Hosting, servers, automations, secret names, rollback | Before touching anything outside the repository |
| `04-tracking-and-consent.md` | What is measured, consent, events, monitoring | Before adding or changing a tag, event or form |
| `05-plans.md` | Agreed plans not yet done | When asked what is next |
| `06-open-items.md` | Decisions waiting for the owner, untested things, leftovers | Every session |
| `07-runbooks.md` | Step lists for routine tasks | Before a routine task |
| `session-log-YYYY-MM.md` | What was asked and done, by date | When a past decision is unclear |

## Where Everything Lives

| What | Where | Branch or environment | State on [YYYY-MM-DD] |
|---|---|---|---|
| Website source | [repository name] | [main, deploys by itself] | [commit or version] |
| Live site | [https://www.example.com] | production | [version] |
| Staging site | [address or "none"] | | |
| Automations and servers | see `03-servers-and-automations.md` | | |
| Design files, research, briefs | [folder or tool] | | |

## The Five Things Most Likely To Go Wrong

Keep this list to five. Replace an item when a worse trap appears.

1. [For example: never edit files on the server. Change the repository and deploy.]
2. [For example: after any text change in the source language, run the export and the checks.]
3. [For example: the cache serves the old page after deploy. Purge by the runbook, then verify.]
4. [For example: never delete records in the sales system. Test records stay until the owner says.]
5. [For example: the newsletter sender stays off until the owner names the audience.]

## Session Habits

1. Read before acting: this file, `01`, `06`.
2. Record every decision the owner makes, in their own words, with the date, in `01`.
3. Change the repository, never the server.
4. Verify after every deploy, on the live site.
5. Report what was not verified.
6. Before ending: update `06`, add a session log entry, update "State on" above.
