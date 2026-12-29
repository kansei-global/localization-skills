# Keeping The Handbook Small And Current

A handbook fails in two ways. It goes stale, and the agent acts on old facts. Or it grows, and the
agent stops reading it. Both are prevented by routine, not by effort.

## The Update Routine

### During The Session

| When this happens | Update this, right away |
|---|---|
| The owner decides or corrects something | `01`, with date, reason and their words |
| A fact about the site changed (page added, script renamed) | `02` |
| A server or automation was deployed | `03`: live version, previous version, date |
| A tag, event or consent setting changed | `04` |
| Something was built and not fully verified | `06`, under built and not verified |
| A test record was created in a live system | `06`, under test records |
| A runbook step was wrong or missing | `07`, fix the step |

"Right away" matters. A session can end without warning, and whatever was only in the
conversation is gone.

### At The End Of The Session

1. Close finished items in `06`, add new ones.
2. Update "State on" in the start file to the current version and date.
3. Add the session log entry: asked, done, decided, verified, not verified, left open.
4. Run the checker. Fix errors.
5. Commit the handbook with the work.

### Monthly, Or When It Feels Heavy

1. Read every numbered file top to bottom. For each line ask: is this still true, and would a new
   session need it?
2. Update each file's "Last reviewed" date only after reading it. The date is a claim.
3. Start a new session log file for the month.
4. Move finished plans out of `05`. Move closed items out of `06`.
5. Review the five traps in the start file. Replace any that no longer bite.
6. Run a cold test: a fresh session, one routine task, no other context.

## Size Limits

| File | Target | When it is over |
|---|---|---|
| Start file | About 120 lines | Cut. Move detail to the numbered files |
| Decisions and rules | About 200 lines | Merge duplicates, move replaced decisions to an archive file |
| Other numbered files | About 200 lines each | Split the largest topic into its own numbered file and index it |
| Session log | No limit, one file per month | Never loaded in full. Search it |

The limits are about attention, not storage. What is read every session has to stay short. What
is searched on demand may grow.

## What Belongs Where

| Kind of content | Goes to | Not to |
|---|---|---|
| A rule or decision | `01` | The log only |
| A stable fact | `02` to `04` | The start file |
| How to do a task | `07` | Scattered across rules |
| What happened and when | The session log | Numbered files |
| Something uncertain | `06` | Stated as fact in `02` to `04` |
| A long document (research, a full plan, a brief) | Its own file elsewhere, linked from `05` | Pasted into the handbook |
| Copies of source files | A `snapshots/` folder with the date, if needed at all | Inline |

One fact lives in one place. When another file needs it, it points: "see `03`". Two copies of a
fact become two versions of it.

## Archiving

- **Replaced decisions:** strike them in `01` and keep them, with the date and what replaced them.
  When the replaced section grows long, move it to `archive/decisions-replaced.md`.
- **Finished plans:** remove from `05`. Their results are now facts in `02` to `04`. One line in
  the session log says the plan was completed.
- **Closed open items:** remove from `06`, with a log line.
- **Old logs:** keep every month's file. They are the only record of why.

Never rewrite the session log to make it tidier. Its value is that it was written at the time.

## When The Handbook And Reality Disagree

It will happen: someone changed the site by hand, a deploy was made from another machine, a
setting was switched in a console.

1. Do not act on either version yet.
2. Find out which is true by observing: the live response, the deployed version id, the
   repository history.
3. If reality changed for a good reason, update the handbook and log it.
4. If reality drifted by mistake (a server edit, an old copy deployed), tell the owner before
   repairing it. The repair may remove something they wanted.
5. Add a line under "Lessons From Incidents" if the drift cost anything.

A common drift: a second copy of some code, for example on a laptop, falls behind the deployed
version, and a deploy from it removes live features. List such copies in `06` and in the registry,
with what must be done before deploying from them.

## Several Agents Or People

- The handbook is the shared state. Whoever changes the site updates it in the same commit.
- A helper agent given part of a task gets the relevant rules copied into its instructions, since
  it may not read the handbook. Include the hard limits every time.
- When a helper reports that the owner refused an action, record the refusal as a decision. Do
  not attempt the same thing another way.
- On a conflict between two edits of the handbook, keep both facts, mark the uncertainty in `06`,
  and resolve it by observation.

## Signs The Handbook Is Failing

| Sign | Likely cause | Fix |
|---|---|---|
| The agent asks something the handbook answers | The answer is buried or the file is not read | Move it up, or fix the instruction snippet |
| The owner repeats a correction | Corrections are not recorded as rules | Record at the time, in their words |
| A rule is broken | No reason given, or the rule sits far from the action | Add the reason, move it into the runbook step |
| Facts are wrong | Updates are deferred | Update during the session, review monthly |
| Nobody trusts it | A few wrong facts | A full read-through with observation, new review dates |
| The start file scrolls for pages | Everything was marked important | Cut to the index and five traps |
