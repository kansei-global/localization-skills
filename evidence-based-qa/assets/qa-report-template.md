# QA Report: [Short Name Of The Change]

Date: [YYYY-MM-DD]. Result: [done and verified / done with open items / not done].

## 1. What Changed

| File or page | Change |
|---|---|
| [path or URL] | [one line] |

Live version: [commit or build id]. Deployed: [time, and how you confirmed it].

## 2. What Was Checked And How

| # | Check | Where | Widths | Result | Evidence |
|---|---|---|---|---|---|
| 1 | [Done statement 1] | local | 1366, 390, 320 | pass | [qa-after/pricing-390.png, bounds 16,412,358,48] |
| 2 | [Overflow on touched pages] | local | 1366, 390, 320 | pass | [overflow 0 px on all] |
| 3 | [Console errors and failed requests] | local | all | pass, 0 new | [qa-after/report.md] |
| 4 | [RTL version] | local | 390 | pass | [dir rtl, screenshot opened] |
| 5 | [Form: empty submit] | local, request intercepted | 390 | pass | [message "Enter your email" shown, no request sent] |
| 6 | [New content is live] | live | n/a | pass | [status 200, string found 1 time] |
| 7 | [Live pages measured] | live | 1366, 390 | pass | [qa-live/report.md] |
| 8 | [Untouched page] | live | 390 | pass | [qa-live/about-390.png] |

Screenshots opened and looked at: [all / list the ones opened].
Checks that needed a retry: [none / which, and what the first result was].

## 3. What Was Not Checked

| Item | Why not | Risk if wrong |
|---|---|---|
| [Real phone, browsers other than Chromium] | [not available in this session] | [layout differences] |
| [Email arrival after form submit] | [no real submit was sent] | [lead gets no confirmation] |
| [Wording in languages I cannot review] | [needs a native reader] | [wrong or awkward text] |

### Existing Problems, Found And Not Fixed

- [Page, width, measured value. Present before this change.]

### Test Records Created

- [None / system, record name, date. Left in place.]

## Evidence

- Before: [path to qa-before/]
- After, local: [path to qa-after/]
- After, live: [path to qa-live/]
