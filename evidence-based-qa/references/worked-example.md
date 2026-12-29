# Worked Example: Northwind Tools

Northwind Tools is a fictional company that sells hand tools online at `www.example.com`. The site
is static, has an English version and an Arabic version under `/ar/`, and deploys when the main
branch is pushed. Everything below is invented to show the level of detail expected.

## The Request

> "The Request A Catalog button on the catalog page is hidden behind the cookie bar on my phone.
> Fix it."

## Step 1: Definition Of Done

| # | Statement | Check |
|---|---|---|
| 1 | At 390 and 320 wide, `#request-catalog` is not covered by any element while the cookie bar is showing | selector check, `coveredBy` empty |
| 2 | The same on `/ar/catalog/` | same check, `--expect-dir rtl` |
| 3 | The cookie bar still shows on a first visit and its Accept button is reachable | selector `#cookie-accept` visible and not covered |
| 4 | No touched page overflows at 1366, 390 or 320 | overflow 0 |
| 5 | No new console errors | `--compare` |
| 6 | The live catalog page serves the new stylesheet | status 200, new rule present in the CSS response |

Known limit: no real phone and no reader of Arabic in this session.

## Step 2: Before State

```
node scripts/qa-measure.js --url http://localhost:8080/catalog/ --url http://localhost:8080/ar/catalog/ \
     --widths 1366,390,320 --selectors "#request-catalog,#cookie-accept" --block-external --out qa-before
```

Result: 6 checks, 6 problems.

- `/catalog/` at 390 and 320: `#request-catalog` is covered by `div#cookie-bar`.
- `/ar/catalog/` at 390 and 320: the same.
- `/catalog/` at 320: overflow 38 px, first cause `table.sizes`.
- `/ar/catalog/` at 320: overflow 38 px, first cause `table.sizes`.

The last two are not part of the request. They are now on record as existing.

## Step 3: The Change

One file, `styles.css`: the button was `position: fixed; bottom: 16px`. The cookie bar is also
fixed to the bottom. The page now reserves space for the bar while it is shown, by adding a class
on `body` and a bottom offset on the button equal to the bar's height. Left and right values in
the rule were replaced with `inset-inline-start`, so the Arabic page mirrors without a second rule.

## Step 4 And 5: After State, Both Languages

```
node scripts/qa-measure.js --url http://localhost:8080/catalog/ --url http://localhost:8080/ar/catalog/ \
     --widths 1366,390,320 --selectors "#request-catalog,#cookie-accept" --block-external \
     --out qa-after --compare qa-before/results.json
```

Result: 6 checks, 2 problems, 0 new. Fixed since the earlier run: 4 (the covered button, both
languages, both phone widths). Still present and marked EXISTING: the 38 px table overflow at 320
on both pages.

## Step 6: Screenshots

All six opened. At 320 on the Arabic page the button label wraps to two lines. It is readable and
inside the viewport. Noted for the owner, not changed.

## Step 7: Interaction

Driven by hand in the browser at 390: clicked Accept on the cookie bar. The bar closed and the
button moved down to its normal offset. Clicked the button: the catalog request form opened. The
form itself was not changed and was not submitted.

## Step 8: Live

- Pipeline for the new commit: finished, success.
- `curl` on `https://www.example.com/styles.css` with a no-cache header: status 200, the new rule
  `body.cookie-bar-open` found once.
- The measurement script against the two live URLs at 1366 and 390, without `--block-external`:
  0 new problems, `#request-catalog` not covered.
- Untouched page `/about/` at 390: clean.

## Step 9: The Report

**Result: done and verified, with two existing problems reported.**

**1. What changed**

| File | Change |
|---|---|
| `styles.css` | The fixed catalog button now sits above the cookie bar while the bar is showing. Uses logical properties, so the Arabic page mirrors |

Live version: commit `a1b2c3d`, pipeline success confirmed.

**2. What was checked and how**

| # | Check | Where | Widths | Result | Evidence |
|---|---|---|---|---|---|
| 1 | Button not covered, English | local and live | 390, 320 | pass | `coveredBy` empty, `qa-after/...catalog-390.png` |
| 2 | Button not covered, Arabic | local and live | 390, 320 | pass | `dir` rtl, `coveredBy` empty |
| 3 | Cookie Accept reachable | local | 390, 320 | pass | visible, not covered, clicked by hand |
| 4 | Overflow | local | 1366, 390 | pass | 0 px |
| 5 | Console errors | local | all | pass | 0 new |
| 6 | New stylesheet is live | live | n/a | pass | status 200, rule found |
| 7 | Untouched page | live | 390 | pass | `/about/` clean |

All screenshots opened. No check needed a retry.

**3. What was not checked**

| Item | Why not | Risk if wrong |
|---|---|---|
| A real phone, Safari, in-app browsers | Chromium only in this session | The bottom offset can differ where the browser toolbar overlaps the page |
| The catalog request form | Not part of the change, not submitted | None from this change |
| Arabic wording | No Arabic reader | None from this change, no text was edited |

Existing problems, found and not fixed:

- `/catalog/` and `/ar/catalog/` at 320: the sizes table makes the page 38 px wider than the
  screen. Present before this change.
- `/ar/catalog/` at 320: the button label wraps to two lines.

Test records created: none.
