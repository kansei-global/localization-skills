# Before And After Comparison

A page that is being changed is rarely clean to begin with. If you only measure after your change,
you cannot tell which problems are yours. A baseline fixes that.

## Taking The Baseline

Measure before the first edit, with the exact scope you will use afterwards:

```
node scripts/qa-measure.js --urls urls.txt --widths 1366,390,320 \
     --selectors "h1,nav,form,#send" --out qa-before
```

Keep the folder until the report is written. Good sources for a baseline, in order of preference:

1. The local build before your edit. Same environment as the after run, so differences are yours.
2. The previous commit, checked out to a separate folder and served on another port.
3. The live site before deploy. Differences can then also come from the environment (cache,
   third-party scripts, server headers). Say so in the report.

If no baseline was taken, say it plainly and treat every problem found as possibly new.

## Running The Comparison

```
node scripts/qa-measure.js --urls urls.txt --widths 1366,390,320 \
     --selectors "h1,nav,form,#send" --out qa-after --compare qa-before/results.json
```

Each problem is then marked:

| Mark | Meaning | What you do |
|---|---|---|
| NEW | Not in the baseline | Yours until proven otherwise. Fix it or explain it before reporting done |
| EXISTING | In the baseline too | Report it under existing problems. Do not fix it without asking, unless it is part of the request |
| Fixed | In the baseline, gone now | Report it. If you did not intend it, find out why before taking credit |

The exit code is 1 only when there are NEW problems.

Use the same URLs, widths and selectors in both runs. A problem can only be reported as fixed if
the second run looked at the same page, at the same width, with the same checks.

## When The URL Changes Between Runs

Problems are matched by URL, width and text. If the baseline came from another address (live site
against a local build, or another port), the URLs differ and everything will be marked NEW. Two
ways around it:

- Serve the baseline build and the changed build on the same address, one after the other.
- Compare by hand: read both `report.md` files side by side.

## Reading Differences That Are Not Yours

Some differences come from outside the change:

- **Third-party scripts** fail on and off. A failed request to an outside host that appears in one
  run and not the other is usually this. Rerun once. If it flips, report it as unstable, not fixed.
- **Time-dependent content** (dates, rotating banners, stock levels) changes text length and can
  create or remove an overflow.
- **Cache and cookies.** A cookie bar shows on the first visit only. The script uses a fresh
  browser context for every page and width, so the first-visit state is what you measure. Test the
  dismissed state yourself when it matters.
- **Fonts.** A web font that fails to load changes every text width.

When a difference flips between two identical runs, it is not evidence of anything. Say that the
result was unstable and give both observations.

## Comparing Screenshots

Numbers match automatically. Pictures do not. Open the before and after screenshot of each page and
width next to each other and look at:

- The area you changed: is it as intended.
- The areas above and below it: did they move.
- The header and footer: shared components break quietly.

An automated pixel diff can point to where to look, but it also fires on every anti-aliasing
change. Use it as a pointer, never as the verdict.

## Existing Problems In The Report

List them in part three, separate from your own open items, each with its measured value:

> Existing before this change, not fixed: cookie bar covers the footer links at 320 wide
> (covered by `div#cookie-bar`). Legal page overflows by 42 px at 320.

This protects the owner (they learn about real defects) and the work (your change is not blamed
for them later).
