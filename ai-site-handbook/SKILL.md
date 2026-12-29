---
name: ai-site-handbook
description: Sets up and maintains the written memory an AI agent needs to manage a website across many sessions without repeating mistakes. Creates a small handbook folder - a start-here file, dated decisions and standing rules with reasons, site map and build facts, a servers and automations registry (secret names only, never values), tracking and consent setup, plans, open items, runbooks for routine tasks (edit, deploy, verify, roll back, add a language, publish an article) and a session log - plus the habit rules that make it work. Covers how to write rules an agent will follow, how to keep the handbook small and current, and what must never be written into it. Use when the user says "set up a handbook for my site", "the agent keeps forgetting what we decided", "document the site for the AI", "write runbooks", "create a decisions log", or "onboard an agent to this website".
license: MIT
---

# AI Site Handbook

## What This Skill Produces

A folder of nine plain Markdown files that lives in the website's repository and acts as the
agent's memory between sessions:

| File | Holds |
|---|---|
| `00-START-HERE.md` | Index, where everything lives, the five worst traps, session habits |
| `01-decisions-and-rules.md` | Owner decisions and standing rules, each with date, reason and source |
| `02-site.md` | Stack, build, site map, shared parts, forms, languages |
| `03-servers-and-automations.md` | Hosting, registry of servers and automations, secret names, switches, rollback |
| `04-tracking-and-consent.md` | Tools, consent, events, monitoring |
| `05-plans.md` | Agreed direction not built yet |
| `06-open-items.md` | Waiting for the owner, unverified, known defects, test records |
| `07-runbooks.md` | Step lists: edit, deploy, verify, roll back, add a language, publish an article |
| `session-log-YYYY-MM.md` | What was asked, done, verified and left open, by date |

It also produces a short snippet for the agent's instruction file that makes reading the handbook
the first act of every session, and a checker script that finds missing files, stale files and
anything that looks like a secret.

## When To Use It

Use it when a site will be worked on over many sessions, by one agent or several, with or without
people in between. Signs that it is needed: the agent asks the same question twice, a decision
made last week is undone this week, a fix is applied to the server and lost on the next deploy,
nobody knows which automation sends which email.

Do not use it for a one-off change to a site you will not touch again. Do not use it as product
documentation for visitors or as a design system. See the `brand-book-builder` skill for brand
rules and the `evidence-based-qa` skill for the testing discipline the runbooks refer to.

## What To Find First

Look in the repository first. Ask the owner only for what cannot be found.

| Find | Where to look | Ask the owner if |
|---|---|---|
| Stack, build and deploy | Config files, pipeline files, readme | The deploy is manual or undocumented |
| Pages and languages | Folder tree, sitemap, language config | A page exists live and not in the source |
| Forms and where they send | Form markup and scripts | The endpoint's effect is unclear |
| Servers and automations | Config, pipeline, function folders | They live in consoles you cannot see |
| Tracking and consent | Script tags, consent code | Always confirm the rules with the owner |
| Standing rules | Earlier notes, commit messages, chat history the owner shares | Always. Rules come from the owner |
| What must never be touched | Nowhere reliable | Always ask |

Ask the owner these five questions in one message. They cannot be derived:

1. What must never be changed, deleted or sent without asking you first?
2. What went wrong before that must not happen again?
3. Which rules do you find yourself repeating?
4. Who decides what, and who reviews each language?
5. How much may the agent do without stopping for approval?

## The Workflow

### 1. Choose The Location

Default: `docs/handbook/` in the website repository, so the handbook is versioned with the code it
describes and travels with every clone. If several repositories are involved, put it in the main
one and list the others in the start file. Do not keep it only in chat memory or on one machine.

### 2. Copy The Templates

Copy every file from `assets/handbook/` into the folder. Rename `session-log-YYYY-MM.md` to the
current month. Keep the numbers in the file names: they give a reading order and a stable way to
refer to a file ("see `03`").

### 3. Fill The Facts From The Source

Fill `02`, `03` and `04` by reading the repository and, where you have access, the live system.
Write only what you observed. For anything you could not confirm, write "not confirmed" and add a
line to `06-open-items.md`. A handbook with a wrong fact is worse than one with a gap, because the
next session will trust it.

For `03`, list every server, function, scheduled job and integration in one registry: what it
does, what triggers it, what it reads and writes, where its source is, which version is live,
which version came before. For secrets write the name and where it is stored. Never the value.

### 4. Record Decisions And Rules

Fill `01` from the owner's answers and from any history they share. Each line follows one format:

`YYYY-MM-DD Rule. Reason: why. Source: "the owner's own words" or where it was learned.`

Quote the owner. Do not tidy their words into your own, because the paraphrase drifts. Read
`references/writing-rules-agents-follow.md` before writing this file.

### 5. Write The Runbooks

For each routine task write the steps with the exact commands, the line or state that means
success, and how to go back. Run each runbook once while writing it. A runbook that was never run
is a guess. The template covers: start of a session, edit, deploy, verify after deploy, roll back,
add a language, publish an article, change a server or automation, end of a session. Add the ones
this site needs and delete the ones it does not.

### 6. Fill Plans And Open Items

`05` gets only what the owner has agreed to, with a status. `06` gets everything waiting: owner
decisions, things built and never verified end to end, known defects, test records left in live
systems, copies that are out of date. Be blunt in `06`. It is the file that stops false confidence.

### 7. Write The Start File Last

Now that the rest exists, write `00-START-HERE.md`: what the site is in three sentences, the index
table, where everything lives with the current version, and the five things most likely to go
wrong. Five, not fifteen. Pick the mistakes that are both likely and costly. Keep the file under
about 120 lines. It is read every session, so every line costs attention every time.

### 8. Wire It Into The Agent

Paste the snippet from `assets/agent-instructions-snippet.md` into the file the agent reads at the
start of a session. Without this step the handbook exists and nobody opens it.

### 9. Check It

```
python3 scripts/handbook_check.py docs/handbook
```

Fix every error. Then test the handbook the way it will be used: start a fresh session with no
other context, give the agent one routine task, and watch whether it finds what it needs. Where it
asks a question the handbook should have answered, fix the handbook.

### 10. Keep It Alive

The handbook is updated in the same session as the work, never "later". Read
`references/keeping-it-small-and-current.md` for the upkeep routine and the size limits.

## The Habit Rules

These five rules go into the start file and the instruction snippet. They are the reason the
handbook works.

1. **Read before acting.** Start file, decisions, open items. Then the runbook for the task.
2. **Record every decision the owner makes, in their own words,** with the date, in the same
   session. If the owner corrects you, that is a decision: record it so the next session does not
   need the same correction.
3. **Edit the repository, never the server.** A change made on the server is lost on the next
   deploy and invisible to everyone else. If an emergency forces a server change, copy it back to
   the repository in the same session and write it in the log.
4. **Verify after every deploy,** on the live site, with a check that would fail if the old
   version were still being served.
5. **Report what was not verified.** Every report names the things that were not checked.

## What Must Never Be Written Into The Handbook

- Secret values: passwords, API keys, tokens, private keys, connection strings, session cookies.
- Addresses that act as secrets: webhook addresses, signed links, admin links with tokens.
- Personal data of customers, leads or staff: names, emails, phone numbers, message contents.
  Refer to a record by its system and id or by a test name.
- Payment details of any kind.
- Anything the owner said in confidence about people or deals.
- Instructions for getting around a login, a bot check or a network block.

Write the name of the secret and where it is stored. If a secret is ever pasted into a file or a
chat by mistake, tell the owner so it can be rotated. Removing the line does not make it safe,
because version history keeps it.

## The Scripts

`scripts/handbook_check.py` checks a handbook folder. Standard library only, reads only the folder
you name, writes nothing and sends nothing.

```
python3 scripts/handbook_check.py HANDBOOK_DIR [--max-age-days 90] [--max-lines 200]
        [--start-max-lines 120] [--today YYYY-MM-DD] [--strict]
```

| Level | Finding |
|---|---|
| ERROR | A required file is missing |
| ERROR | A line looks like a secret value. The value is not printed, only file, line and kind |
| ERROR | A handbook file is named in backticks and does not exist |
| WARNING | No "Last reviewed" date, or older than the limit |
| WARNING | A file is over the line limit |
| WARNING | A line in the decisions file has no date |
| WARNING | The start file does not name every numbered file |
| INFO | Placeholders in square brackets still unfilled |

Exit code 0 means no errors, 1 means errors (with `--strict` warnings count too), 2 means a usage
error. The secret check is pattern based. It can miss a secret and it can flag a harmless long id,
such as a full-length commit id. Use short ids. It does not replace reading the file yourself.

## Reference Files

- `references/writing-rules-agents-follow.md` - how to phrase a rule so an agent obeys it: form,
  reason, scope, examples of weak and strong rules. Read before filling `01` and `07`.
- `references/keeping-it-small-and-current.md` - the update routine, size limits, what to archive,
  how to handle conflicts between the handbook and reality. Read when the handbook is a month old
  or feels heavy.
- `references/worked-example.md` - a filled start file, decisions file and one runbook for a
  fictional company. Read once to see the tone and the level of detail.
- `assets/handbook/` - the nine template files. Copy at step 2.
- `assets/agent-instructions-snippet.md` - the snippet for the agent's instruction file.

## Rules That Must Hold

1. Every decision and rule has a date, a reason and a source.
2. Facts are observed, or marked "not confirmed".
3. Secret names only. The checker reports no secret findings.
4. One fact lives in one file. Other files point to it.
5. The start file fits on about two screens and lists at most five traps.
6. Every runbook was run at least once and states what success looks like.
7. Nothing is deleted from the decisions file. Replaced decisions are struck and kept.
8. The handbook is committed together with the work it describes.
9. A plan is not permission. Acting on a plan needs the approval the plan itself names.

## Output Format

When setting up, deliver:

1. The handbook folder, filled, with a list of the files.
2. The output of `handbook_check.py`.
3. A list of what is marked "not confirmed" and what the owner still needs to answer.
4. The exact text added to the agent's instruction file and where it was added.

When maintaining, state at the end of each session which handbook files were updated.

## Final Checklist

- [ ] The folder is in the repository, not only on one machine.
- [ ] All nine files exist and each has a "Last reviewed" date.
- [ ] The start file names every other file and lists at most five traps.
- [ ] Every line in the decisions file has a date, a reason and a source.
- [ ] The registry lists every server and automation with live and previous version.
- [ ] No secret values, private addresses or personal data anywhere.
- [ ] Each runbook was run once and says how to confirm success and how to go back.
- [ ] Open items separate "waiting for the owner" from "not verified" from "known defects".
- [ ] The agent's instruction file points to the handbook.
- [ ] The checker shows no errors.
- [ ] A fresh session, given one task, found what it needed.

## Common Mistakes

- **Writing a history instead of a handbook.** The agent needs the current state and the rules.
  The story of how things got there belongs in the session log.
- **Rules without reasons.** "Never touch the footer" gets broken. "Never touch the footer links:
  they are legally required" does not.
- **Paraphrasing the owner.** Their words carry the limits. Quote them.
- **One giant file.** Nobody reads past the first screen. Split by question, keep each file short.
- **The same fact in three places.** Two of them will go stale.
- **A start file that lists everything.** If fifteen things are critical, none are.
- **Copying a secret "just for now".** Version history keeps it after the line is removed.
- **Updating the handbook at the end of the week.** By then the session that knew is gone.
- **Treating a plan as approval.** The owner agreed to a direction, not to every step.
- **Recording what was done and not what was left.** The open items file is the valuable one.
- **Never testing the handbook cold.** It reads clearly to the session that wrote it. Only a fresh
  session shows what is missing.
