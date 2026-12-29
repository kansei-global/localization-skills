# Runbooks

Last reviewed: [YYYY-MM-DD]

Step lists for routine tasks. Follow them in order. If a step fails, stop and report. Do not
improvise a way around it. When a runbook turns out to be wrong, fix it here in the same session.

Each runbook has: when to use it, the steps with exact commands, the line or state that means
success, and how to go back.

## Start Of A Session

1. Open the repositories listed in `00-START-HERE.md` and pull the current state.
2. Read `00-START-HERE.md`, `01-decisions-and-rules.md` and `06-open-items.md`.
3. Read the newest entries of the session log.
4. Compare "State on" in the start file with the real state (`git log -1`, live version). If they
   differ, find out why before changing anything.

## Edit Text Or Layout

1. Take a before measurement of the pages you will touch (see the `evidence-based-qa` skill).
2. Edit the source files in the repository. [Name the files that hold text and those that hold layout.]
3. Run the checks: `[command]`. Success looks like: `[line]`.
4. Preview locally: `[command]`, at [address]. Check at desktop, phone and 320 widths.
5. If the site has other languages, [export the changed text / flag the changed strings] by `[command]`.
6. Commit with a message that says what changed and why.

## Deploy

1. Confirm the checks passed and the working tree holds only what you intend to ship.
2. `[command that triggers the deploy, for example a push to the main branch]`.
3. Wait for the pipeline. Read its result at [where]. Success looks like: `[state]`.
4. If a cache needs clearing: `[command or console step]`.
5. Go to "Verify After Deploy". A deploy is not finished until that passes.

## Verify After Deploy

1. Request each changed address: status 200 and a string that only the new version has.
2. Open the changed pages in a browser at desktop and phone widths. Look at them.
3. Check one page you did not change.
4. Run the monitor: `[command]`. Success looks like: `[line]`.
5. Write in the report what was verified and what was not.

## Roll Back

Use when a deploy broke something and a fix is not immediate.

1. `[command that restores the previous version, for example revert the commit and push]`.
2. Wait for the pipeline, clear the cache.
3. Run "Verify After Deploy" against the restored state.
4. Tell the owner what was rolled back and why. Add an incident line to `01-decisions-and-rules.md`.

## Add A Language

1. Confirm with the owner: the language, who translates, who reviews, which pages come first.
2. Add the language to [the language list or config] with its code and direction.
3. Produce the translation files from the source set: `[command]`.
4. Build the language version: `[command]`. For an RTL language (such as Arabic or Hebrew) confirm
   `dir="rtl"` on the page and check mirrored layout.
5. Run the localization checks: `[command]`.
6. Measure every page at desktop, phone and 320 widths.
7. A native reader reviews the wording. Record who and when.
8. Publish: add the language to the switcher, the alternate-language links and the sitemap.
9. Add the language to `02-site.md` and close the plan in `05-plans.md`.

## Publish An Article

1. Add the article source at [path] with [required fields: title, date, summary, images].
2. Add it to [the index, registry or feed].
3. Run the checks: `[command]`.
4. Preview the article page and the listing page at desktop and phone widths.
5. Deploy, then verify: the article address returns 200, it is in the listing, the sitemap and the feed.
6. Do not trigger any email about the article unless the owner asked for it.

## Change A Server Or Automation

1. Read its row in `03-servers-and-automations.md`. Get the current live source, not an old copy.
2. Change, test with requests that create nothing (an empty request must be refused).
3. Deploy. Keep the previous version id.
4. Update the row: live version, previous version, date.
5. Record the change in the session log.

## End Of A Session

1. Add new owner decisions to `01-decisions-and-rules.md`, in their words, with today's date.
2. Update `06-open-items.md`: close what was closed, add what is new.
3. Update "State on" in `00-START-HERE.md`.
4. Add a session log entry.
5. Run `handbook_check.py` on this folder and fix every error.
6. Commit the handbook with the work.
