# Browser Checks With Playwright

`scripts/browser_checks.js` is a template. It works as it is for pages whose content is visible on load. Adapt it for menus, dialogs and forms.

## Requirements

- Node 18 or later.
- The `playwright` package and a Chromium build: `npm install playwright`, then `npx playwright install chromium`. The script exits with code 2 and a hint when the package is missing.
- A local web server on the built folder, for example `python3 -m http.server 8000 -d dist`. Do not point the script at a production site.

## What It Does

For each path and each width it opens the locale page and the source page of the same path and measures both in the page:

| Measure | How | Reported as |
|---|---|---|
| Status and errors | Response status, uncaught script errors, console errors (network errors from blocked outside requests are ignored) | "opens without errors" |
| Language and direction | `lang` attribute of `<html>`, computed `direction` of `<body>` | "lang is", "direction is" |
| Horizontal overflow | `documentElement.scrollWidth` minus `clientWidth`. Lists visible elements whose box leaves the viewport or whose content is wider than their box, skipping those inside scroll containers | "no horizontal overflow" |
| Cut text | Leaf elements with `overflow-x: hidden` or `clip` whose content is wider than the box. Elements cut in the same way on the source page are not counted | "no cut text" |
| Source text on screen | Visible text nodes and text attributes of the locale page that equal one on the source page, with at least `--min-words` words. `translate="no"`, `code` and `pre` are skipped | "no source text left on screen" |

Every request that does not go to `--base` is aborted unless `--allow-external` is given. Fonts or scripts from outside hosts therefore do not load. If the layout depends on a web font from another host, serve the font locally for the test, or allow outside requests after checking that no form or tracker can fire.

## Options

| Option | Default | Use |
|---|---|---|
| `--base` | required | Address of the local server. |
| `--locale` | required | Path prefix of the locale, for example `/ar/`. |
| `--source` | `/` | Path prefix of the source language. |
| `--paths` | `/` | Comma separated page paths below the prefix. |
| `--widths` | `390,1366` | Viewport widths in CSS pixels. Add `768` for a tablet layout, `320` for small phones. |
| `--lang`, `--dir` | not checked | Expected values. Always pass both. |
| `--min-words` | `3` | Shortest text that counts as left-over source text. |
| `--allow-same` | none | File with exact texts that may stay in the source language. |
| `--shots` | none | Folder for full-page screenshots. |
| `--no-source-text-check` | off | Skip the comparison with the source page. |
| `--allow-external` | off | Let outside requests through. |

## Adding States

Content that appears only after an action is not measured on load. Add steps to the `INTERACTIONS` list near the top of the script. Each step runs on the locale page and on the source page, then both are measured again.

```js
const INTERACTIONS = [
  { name: 'menu', run: async page => { await page.click('#menu-button'); } },
  { name: 'form-errors', run: async page => { await page.click('form button[type=submit]'); } },
  { name: 'dialog', run: async page => { await page.click('[data-open="quote"]'); } },
];
```

Guidelines:
- Use selectors that are the same in every language: ids and data attributes, never visible text.
- A step that fails on a page where the element does not exist is reported as an error. Guard it: `if (await page.locator('#menu-button').count()) ...`.
- Steps run in order on the same page. Close what you open if the next step needs a clean state.
- With outside requests blocked, a form submit goes nowhere. To test the confirmation state, answer the request locally with `page.route` and a stub response. Never post test data to a real endpoint.
- States to cover for most sites: open mobile menu, each dialog or panel, form with validation errors, form after sending, cookie or consent bar, expanded accordion items.

## Reading Failures

| Failure | Look at |
|---|---|
| Overflow at 390 only | A row that does not wrap, a table, a long word without a break opportunity, a fixed-width element. |
| Overflow in a right-to-left locale only | Elements positioned with `left` or `right`, negative margins on one side, off-screen helpers placed with large left offsets. Scroll left in the screenshot. |
| Cut text | A label longer than its fixed-width control. Raise the width floor, allow wrapping, or shorten the translation with the translator. |
| Direction is `ltr` for a right-to-left locale | `dir` missing on `<html>`, or CSS that sets `direction` on `body`. |
| Source text on screen that the static check did not report | Text inserted by script: a string still hardcoded, or a strings table that did not load for this locale. |
| Script error on the locale page only | A translated string broke a script (an unescaped quote in an inline handler), or the code depends on source-language text. |

## Limits

- One browser engine. Layout can differ in others. Spot check in a second engine before a launch.
- Overflow inside elements that scroll on purpose is not reported.
- Text cut by a fixed height (vertical clipping) is not detected. Look at the screenshots.
- The source-text comparison needs the source page at the same path. Pages that exist only in the locale are skipped for that check.
- Screenshots show layout, they do not judge it. A person looks at them, at least for the home page and one form at each width.
