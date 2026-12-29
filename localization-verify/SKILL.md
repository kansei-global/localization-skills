---
name: localization-verify
description: Runs automated checks that a localized website is complete and safe to publish. Verifies that every string id is translated and current, no source-language text is left in visible content, links stay inside the locale, lang, dir, canonical and hreflang are correct, do-not-translate terms and placeholders are intact, forbidden terms are absent, the sitemap lists the locale, and nothing overflows horizontally at phone and desktop widths. Ships a static checker (Python standard library) and a Playwright browser script template for overflow, direction and visible-text checks. Use when the user says "is the German site ready to publish", "check the translated site", "QA the localization", "find untranslated text", "check hreflang", "does the Arabic or Hebrew version break the layout", "verify the locale before launch", or after every rebuild of a translated site.
license: MIT
---

# Localization Verify

## What This Skill Produces

A pass or fail verdict per locale, backed by evidence:

1. **Static report**: checks on the translation kit and on the built files. Each check prints PASS, FAIL or WARN with the offending ids, pages and texts.
2. **Browser report**: checks in a real browser at a phone width and a desktop width, with optional screenshots.
3. **A short list of what automation did not cover** and a person has to look at.

The checks answer "is anything missing, broken or leaking". They do not answer "is the translation good". That needs a reader of the language.

## When To Use And When Not

Use it after every build of a localized site, before a locale is published for the first time, and as a gate in the release steps afterwards.

Do not use it:
- As a review of translation quality, tone or terminology choices.
- As a full accessibility or SEO audit. It checks the localization-specific parts of both.
- Against a live site you do not own. The scripts read local files and a local server.

## The Unit Convention In Short

The kit checks read the format shared by the localization skills of this pack. The site checks need no kit.

- A **unit** is one translatable piece (element text, attribute value or script string) with a stable **id**.
- A kit is a folder per locale. Each unit is `<div class="u" data-l10n-id="..." data-l10n-type="..." data-l10n-hash="..." data-l10n-note="...">content</div>`.
- `data-l10n-hash` is the hash of the source text a translation was made from. A target unit may carry `data-l10n-state="new"` (not translated) or `"stale"` (source changed since).
- Protected parts are `<span class="l10n-dnt" translate="no">...</span>` and `<i class="l10n-ph" data-ph="1" translate="no"></i>`.

The full convention is defined in the `i18n-foundation` skill.

## What To Ask Or Find First

1. The built site folder: source language at the root, each locale under a path prefix (`/de/`, `/ar/`). If the layout differs, say so and adapt the config.
2. The locale config (`locales.json`): site address, source locale, and per locale `lang`, `dir`, `path`, `published`. If the project has none, write a minimal one. Its shape is in the header of `scripts/verify_static.py`.
3. Which locales to check, and whether each is meant to be published now.
4. Names that must stay untranslated (`dnt`) and text that must not appear (`forbidden`): banned words, a competitor's name, a wrong spelling of the brand, a term the owner rejected.
5. Text that is allowed to stay in the source language: a slogan, a quoted review. It goes in an allow file.
6. Whether Node and Playwright are available for the browser checks. If not, run the static checks and say that overflow was not tested.

## Workflow

### 1. Build Fresh

Run the site's own build for every locale first. Checking an old build is the most common way to get a false pass. If the build has a strict mode that fails on missing translations, use it.

### 2. Run The Static Checks

```
python3 scripts/verify_static.py --config l10n/locales.json --site dist --src site
```

Add `--locale de` to check one locale, `--forbid "text"` for extra banned text, `--allow-same allow.txt` for accepted source-language text, `--json report.json` for a machine-readable result. What each check means and how to fix a failure: `references/check-catalog.md`.

Kit checks (run when kit folders exist next to the config):

| Check | Fails when |
|---|---|
| Every unit is translated | An id of the source kit is missing in the locale or still marked `new`. |
| No translation of changed source | The hash stored with a translation differs from the current source hash. |
| No empty translation | A unit has no text. |
| Placeholders intact | `{name}`, `{{name}}`, `%s` and similar differ between source and translation. A plural form may drop one. |
| Do-not-translate spans intact | Protected text was changed or removed. |
| Inline graphic markers intact | A marker is missing or doubled. |
| No script or frame tags | A translation carries `script`, `iframe`, `object` or `embed`. |
| No unit identical to the source | A translation of three or more words equals the source text and is not in the allow file. |

Site checks (always run):

| Check | Fails when |
|---|---|
| Every page exists in the locale | A source page has no counterpart under the locale prefix. |
| `lang` and `dir` | `<html>` does not carry the values from the config. |
| Canonical | The canonical link is missing or points at another version. |
| Hreflang | The set is not exactly the published locales plus `x-default`, or the source page carries a different set. An unpublished locale carries any. |
| Unpublished is noindex | A locale that is not published lacks `noindex`. |
| Links stay inside the locale | A link or form action points at the source version of a page that exists in the locale. Language links (`<a hreflang>`) are exempt. |
| No broken internal links | A link, image, script or stylesheet points at a file that is not in the build. |
| No source text left | A visible text or text attribute of three or more words is word for word the same as on the source page. |
| Do-not-translate terms present | A protected term is on the source page and not at all on the locale page. Fewer occurrences is a warning. |
| Placeholders present | A placeholder on the source page is gone from the locale page. |
| Forbidden text absent | Any forbidden text appears in visible text or text attributes. |
| No kit markup left | Protection spans or state marks leaked into a built page. |
| Freshness (with `--src`) | A source page or the kit is newer than the built page. |
| Sitemap | `sitemap.xml` exists and misses a page of a published locale. |

Exit code 0 means no check failed.

### 3. Run The Browser Checks

Static checks cannot see rendering. Serve the build locally and run the Playwright template:

```
python3 -m http.server 8000 -d dist
node scripts/browser_checks.js --base http://localhost:8000 --locale /ar/ \
     --paths /,/pricing/,/contact/ --lang ar --dir rtl --shots shots
```

Per page, at 390 and 1366 CSS pixels wide:

1. The page opens with status 200 and without script errors.
2. `lang` is as expected and the computed direction of the body is as expected.
3. No horizontal overflow: the document is not wider than the viewport. Elements that stick out are listed.
4. No cut text: elements that hide overflow and hold more text than fits, unless the source page cuts the same element.
5. No source text on screen: a visible text of the locale page that equals a visible text of the source page.

The script is a template. Requirements and how to extend it for menus, dialogs and form states: `references/browser-checks.md`. It needs the `playwright` package and a Chromium browser. It blocks every request that does not go to the local server, so no form, tracker or outside service is touched by the test.

### 4. Read The Results

- Treat every FAIL as blocking until it is fixed or explicitly accepted by the owner. Accepted source-language text goes into the allow file, with a comment line saying who accepted it.
- Read WARN lines. A warning is a fact that may be intended: an orphan id, a protected term that appears less often because a section was removed for that market.
- Fix at the origin. Missing translation: the kit. Wrong link: the source page or the build. Overflow: the CSS or a layout override in config. Never patch the built page.
- Build again and run both scripts again. A fix is done when the check passes on a fresh build.

### 5. Prove The Checks Can Fail

A check that never fails proves nothing. Once per project, and after changing the scripts or the config, break a copy of the build on purpose and confirm the failure is reported. Recipes: `references/check-catalog.md`, section "Self Test". A pseudo locale (see the `pseudo-localization` skill) is a good positive control for the "no source text left" check, because every translatable string in it is visibly changed.

### 6. Human Review And Verdict

Automation done, a reader of the language still has to look at the built pages (not the kit) for what scripts cannot judge. The list is in `references/human-review.md`. Then state the verdict per locale: publish, or the blocking items.

After publishing, run the static checks in the release steps on every build, and repeat the browser checks after layout changes.

## Scripts

| Script | Needs | What it does | Command line |
|---|---|---|---|
| `scripts/verify_static.py` | Python 3, standard library | Kit and built-file checks listed above. Reads files only. | `python3 scripts/verify_static.py --config LOCALES_JSON --site BUILT_DIR [--locale KEY ...] [--l10n DIR] [--src SOURCE_DIR] [--forbid TEXT ...] [--allow-same FILE] [--min-words 3] [--allow-stale] [--json FILE]` |
| `scripts/browser_checks.js` | Node, the `playwright` package, Chromium | Template. Opens locale pages and their source pages at given widths and compares. | `node scripts/browser_checks.js --base URL --locale /xx/ [--source /] [--paths /,/a/] [--widths 390,1366] [--lang xx] [--dir rtl] [--min-words 3] [--allow-same FILE] [--shots DIR] [--allow-external] [--no-source-text-check]` |

Neither script sends data anywhere. The browser script talks only to the address given in `--base`.

## Rules That Must Hold

1. Check a fresh build, never yesterday's.
2. A locale is published only when the static checks pass and the browser checks pass at a phone and a desktop width.
3. A failure is fixed at its origin and the build is repeated. Built pages are never edited.
4. Exceptions are written down: the allow file for kept source text, a note for every accepted warning.
5. Report what was run and what was not. If the browser checks could not run, say that overflow and direction on screen are unverified.
6. Passing checks are not a statement about translation quality. Say so.
7. Tests never submit real forms or load outside services.

## Reference Files

- `references/check-catalog.md`: read when a check fails or warns. For each check: what it compares, usual causes, fix, known false alarms, and how to make it fail on purpose.
- `references/browser-checks.md`: read before the first browser run and when adding interactions.
- `references/human-review.md`: read before handing a locale to a human reviewer.
- `references/worked-example.md`: read to see a passing run and a deliberately broken run with their output.
- `assets/allow-same.example.txt`: template for the allow file.
- `assets/verification-report.md`: template for the report to the user.

## Output Format

Use `assets/verification-report.md`. In short, per locale:

1. Verdict: ready to publish, or blocked.
2. What ran: build command and time, static checks (count passed, failed, warnings), browser checks (pages, widths, count passed and failed).
3. Failures, each with check name, page or id, evidence, cause, fix.
4. Warnings and whether each is accepted.
5. Not covered by automation, and who reviews it.

## Final Checklist

- [ ] The build is fresh. The freshness check passed or `--src` was not available and this is stated.
- [ ] Static checks: zero failures for every locale to be published.
- [ ] Browser checks ran at about 390 and about 1366 pixels for the key pages, zero failures.
- [ ] For right-to-left locales the direction check passed and screenshots were looked at.
- [ ] Menus, dialogs and form states were added to the browser script or checked by hand.
- [ ] The allow file holds only entries someone accepted, each with a reason.
- [ ] The checks were shown to fail on a deliberately broken copy at least once for this project.
- [ ] A reader of the language reviewed the built pages.
- [ ] The report names what was not tested.

## Common Mistakes

- Running the checks on a build made before the last source edit, and reporting a pass.
- Checking the kit and not the built pages. A complete kit with an unbuilt locale still ships old text.
- Silencing a failure by adding the text to the allow file without asking why it is there.
- Testing one width. Overflow shows at phone width, mirroring problems at desktop width.
- Treating "no source text left" as proof of translation. Text that scripts insert later, images with words, and third-party widgets are not seen by the static check.
- Publishing because all checks are green, without anyone who reads the language opening the pages.
- Forgetting the pages nobody links to: the 404 page, the thank-you page after a form, legal pages.
- Letting tests post to the real form endpoint. Keep outside requests blocked.
