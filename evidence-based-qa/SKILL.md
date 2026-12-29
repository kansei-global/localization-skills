---
name: evidence-based-qa
description: A working discipline for an AI agent or a person who changes a website or web app, so that nothing is reported as working without evidence. Defines done before the work starts, tests in a real browser at desktop and phone widths, in both text directions and each language where relevant, checks the live result after deploy and not only the local build, measures instead of eyeballing (overflow, visibility, console errors, HTTP status, link targets), tests the failure path of forms without sending real data, compares with the state before the change, and ends with a three-part report - what changed, what was checked and how, what was not checked. Includes a Playwright measurement script and report templates. Use when the user says "test it", "verify the fix", "QA this page", "check it on mobile", "check the live site", "did the deploy work", or before reporting any site change as done.
license: MIT
---

# Evidence Based QA

## What This Skill Produces

1. A short definition of done, written before the change is made.
2. A before-state measurement and an after-state measurement of the pages touched.
3. Screenshots at each width, which you have opened and looked at.
4. A report in three parts: what changed, what was checked and how, what was not checked.

The aim is one habit: a claim in a report is either backed by something you observed, or it is
listed as not verified. There is no third kind of claim.

## When To Use It

Use it for any change to something a person will see or use: page text, layout, styles, forms,
navigation, scripts, tracking, redirects, a new page, a new language.

Use a lighter version (steps 1, 6, 9) for changes with no visible surface, such as a comment in a
config file.

Do not use it as a replacement for a security review, an accessibility audit, a load test or a
native-speaker language review. It can run next to them. Say in the report that they were not done.

## What To Find First

Ask, or find in the repository, before starting:

| Input | Why | Default if unknown |
|---|---|---|
| The exact request, in the owner's words | Done is measured against it | Ask. Do not guess scope |
| The pages and components touched | They form the test list | Derive from the diff |
| How to run the site locally | Local tests come first | A static file server on localhost |
| How a change reaches the live site | The live check depends on it | Ask. Never assume a deploy ran |
| The live URL | The final check runs there | Ask |
| Languages and text directions the site has | Each one is a test row | The languages in the page folders |
| Forms on the pages and where they send data | Failure-path tests must not create real records | Treat every form as live |
| What must not be touched | Protected files, live data, paid services | Ask once, write it down |

If a browser automation tool is not available, say so at the start. Do not replace a browser check
with reading the code and calling it tested.

## The Workflow

### 1. Define Done Before Starting

Write three to seven statements that can each be observed as true or false. Use
`assets/done-definition-template.md`.

- Bad: "The form works on mobile."
- Good: "At 390 wide, the Send button is fully inside the viewport, is not covered by another
  element, and an empty submit shows the message 'Enter your email' next to the field."

Include one statement for each of: the requested change, nothing nearby broke, the live site shows
it. Show the list to the owner only if the request was ambiguous. Otherwise proceed.

### 2. Record The Before State

Before editing anything, measure the pages you are about to touch and keep the output:

```
node scripts/qa-measure.js --urls urls.txt --widths 1366,390,320 \
     --selectors "h1,form,#send" --out qa-before
```

This is what lets you separate problems you caused from problems that were already there. Without
it, every defect found later is yours to explain. If you forgot, measure the live site or the
previous commit and say which one you used.

### 3. Make The Change

Keep the change as small as the request. Note every file touched. If you find an unrelated defect,
do not fix it silently. Add it to the report under existing problems.

### 4. Test Locally In A Real Browser

Serve the built site and run the same measurement into a new folder with `--compare`:

```
node scripts/qa-measure.js --urls urls.txt --widths 1366,390,320 \
     --selectors "h1,form,#send" --out qa-after --compare qa-before/results.json
```

Defaults that hold unless the project says otherwise:

- Widths: one desktop width of 1280 or more, one phone width of 375 to 390, and 320 as the narrow
  limit. Add a tablet width (768) when the layout has a breakpoint there.
- Add `--block-external` on local runs so that analytics and third-party scripts receive nothing.
- Name the elements the change is about in `--selectors`. A page can load without errors and still
  be missing the one button the request was about.
- Stop the local server afterwards by its own process id.

### 5. Test Each Direction And Language That Applies

If the site has more than one language, run step 4 for each language version of the changed page,
not just the source language. If it has a right-to-left version (Arabic, Hebrew, Persian, Urdu),
test it as its own row with `--expect-dir rtl`. A fix made with left and right values often breaks
the mirrored layout. Longer languages (German, Finnish, Russian) break buttons and menus that fit
in English. See the `rtl-ltr-bidi` and `localization-verify` skills for deeper checks.

A language you cannot read still gets the mechanical checks. Its wording needs a native reviewer.
Write that in the third part of the report.

### 6. Look At The Screenshots

Open every screenshot the script saved. Numbers do not catch text on top of text, a wrong image, a
heading that wraps into three lines, low contrast, or a menu that is open when it should be
closed. For each screenshot ask:

- Is the thing I changed visible, and does it look as intended?
- Is anything cut off, overlapping, or pushed off the edge?
- Does the page still look like the rest of the site?

If you did not open a screenshot, you did not check that width. List it under not checked.

### 7. Test Interactions And The Failure Path

The measurement script does not click. For anything interactive, drive the browser yourself and
record what happened: open the menu, move through the steps, close the dialog, use the keyboard.

For forms, test the ways they fail before the way they succeed. Read
`references/form-failure-testing.md` first. The rules in short:

- Empty submit, wrong format, too long, oversized file, a second click, the server refusing.
- Every failure must show a clear message next to its cause, and must not lose what was typed.
- Do not send real data. Stop the request in the browser, point the form at a stand-in, or use a
  test mode the owner has approved.
- If a test record in a live system cannot be avoided, mark it plainly as a test, list it in the
  report, and never delete data yourself unless the owner asked.

### 8. Deploy, Then Check The Live Result

A passing local build proves the local build. After the change is deployed:

1. Confirm the deploy finished and which version it shipped. Read the pipeline result.
2. Request the changed URLs and confirm status 200 and the presence of the new content. A cached
   old page also returns 200, so look for a string that only the new version has.
3. Run the measurement script against the live URLs at the same widths. Do not use
   `--block-external` here unless the owner wants tracking kept out of test visits.
4. Check one page you did not change, to catch a shared file that broke.
5. If the old version is still served, find the cache layer (CDN, server cache, service worker)
   and clear it by the project's documented method. Do not report done while the old page shows.

If you cannot deploy or cannot reach the live site, stop at the local evidence and say so.

### 9. Write The Three-Part Report

Use `assets/qa-report-template.md`. Keep it short enough to read in a minute.

1. **What changed.** Files, pages, one line each. The version or commit that is live.
2. **What was checked and how.** A table: check, where (local or live), widths, result, evidence
   (file name of the screenshot or the measured value).
3. **What was not checked.** Everything in scope you did not verify, with the reason. Also the
   existing problems you found and did not fix.

Part three is never empty. If you believe it is empty, you have not thought about real devices,
other browsers, logged-in states, email delivery, or the languages you cannot read.

## The Measurement Script

`scripts/qa-measure.js` opens each URL at each width in Chromium through Playwright and writes
`results.json`, `report.md` and one screenshot per page and width to the output folder.

```
node scripts/qa-measure.js --url URL [--url URL ...] | --urls FILE
     [--widths 1366,390,320] [--height 800] [--out qa-out]
     [--selectors "h1,form,.cta"] [--expect-dir ltr|rtl] [--expect-lang en]
     [--check-links] [--max-links 60] [--block-external] [--viewport-only]
     [--compare earlier/results.json] [--wait 500] [--timeout 30000]
```

What it measures:

| Measure | How | Reported as a problem when |
|---|---|---|
| HTTP status | Response of the page request | 400 or higher, or no response |
| Horizontal overflow | `scrollWidth` against `clientWidth`, plus the elements that reach past the edge | More than 1 px |
| Console and page errors | Browser console `error` messages and uncaught exceptions | Any |
| Failed requests | Requests that failed or returned 400 or higher | Any |
| Broken images | Loaded images with zero natural width | Any |
| Links without a target | Visible `a` with empty, `#` or `javascript:` href | Any |
| Link status (`--check-links`) | One GET per same-origin link | 400 or higher |
| Named selectors | Count, bounds, rendered, cut off, covered at its center | Missing, hidden, cut off or covered |
| Direction and language | `dir` and `lang` of `html` | Differs from `--expect-dir` or `--expect-lang` |

Exit code 0 means no problems, 1 means problems (with `--compare`, only new ones), 2 means a usage
error. It needs Node 18 or newer and the `playwright` package with Chromium installed. It opens
only the URLs you pass, fills in nothing, submits nothing and uploads nothing.

Read `references/measurement-catalog.md` when you need a check the script does not have, such as
tap target size, focus order, text that is clipped inside a box, or tracking events.

## Reference Files

- `references/measurement-catalog.md` - what to measure for each kind of change, with browser
  snippets. Read when planning checks for a change the script does not fully cover.
- `references/form-failure-testing.md` - how to test forms and their failure paths without sending
  real data. Read before touching any form.
- `references/before-after-comparison.md` - how to take a baseline, read a comparison and handle
  problems that were there before. Read when a page already has defects.
- `references/worked-example.md` - a complete run for a fictional company, from done definition to
  report. Read once to see the expected level of detail.
- `assets/done-definition-template.md` - fill in at step 1.
- `assets/qa-report-template.md` - fill in at step 9.

## Rules That Must Hold

1. No claim without an observation. "Should work" is not a result.
2. Reading the code is not a test. A test is something you ran and whose output you saw.
3. Local and live are two different checks. Name which one each result came from.
4. Every width you report was measured and its screenshot was opened.
5. A check that failed is reported as failed, with its output. Do not retry until it passes and
   then report only the pass. If a retry was needed, say so.
6. Never weaken a check to make it pass. If a check is wrong, fix the check and say that you did.
7. Tests do not create real leads, orders, payments or emails to real people.
8. Do not go around bot protection, logins or network blocks to test. Report the block.
9. Existing problems are reported, not hidden and not silently fixed.
10. The report always has a "not checked" part.

## Output Format

Deliver, in this order:

1. The three-part report as text, following the template.
2. The paths of the evidence folders (before, after, live).
3. One line stating the overall result in plain words: done and verified, done with open items,
   or not done.

Reply in the language the owner uses. Keep file names, selectors and measured values as they are.

## Final Checklist

- [ ] Done was written down before the change.
- [ ] A before-state measurement exists, or its absence is stated.
- [ ] Desktop, phone and narrow widths were measured locally.
- [ ] Each language and direction the change touches has its own row.
- [ ] Every screenshot was opened and looked at.
- [ ] Interactions were exercised, not only loaded.
- [ ] Form failure paths were tested and no real data was sent.
- [ ] The deploy was confirmed and the live URLs were measured.
- [ ] One untouched page was checked live.
- [ ] New problems are separated from existing ones.
- [ ] The report has all three parts and part three is not empty.
- [ ] Local servers and browsers you started are stopped.

## Common Mistakes

- **Reporting the local result as the live result.** The deploy may have failed, or a cache may
  still serve the old page.
- **Checking status 200 only.** An error page, a login wall and a cached old version can all
  return 200. Look for content only the new version has.
- **Testing one width.** Most layout defects appear between 320 and 400.
- **Testing only the source language.** The mirrored and the longer languages break first.
- **Trusting the absence of errors.** No console error does not mean the button is visible.
- **Taking screenshots and never opening them.** A saved file is not an observation.
- **Testing the happy path of a form only.** Users meet the failure path first.
- **Creating real records while testing.** A test lead in a sales system costs someone time.
- **Fixing a neighboring defect without saying so.** The owner then cannot tell what changed.
- **Writing "everything works".** Nobody checked everything. Say what was checked.
- **Leaving the not-checked part empty** to make the report look complete.
