---
name: pseudo-localization
description: Generates pseudo locales to find localization defects before any money is spent on translation. Produces an accented pseudo locale with text expanded by about 30 to 40 percent and bracket markers, a mirrored right-to-left pseudo locale, and an optional wide-character one, from a translation kit, a JSON strings file or an HTML page, while protecting tags, placeholders and do-not-translate spans. Exposes hardcoded strings, sentences built by concatenation, truncated and overflowing text, fixed-width layouts and layouts that do not mirror. Ships a working script and a review checklist. Use when the user says "test my site for localization", "is my app ready for translation", "pseudo-localize", "pseudo translate", "find hardcoded strings", "will German fit in my buttons", "test RTL before we translate to Arabic or Hebrew", or before sending content to translators.
license: MIT
---

# Pseudo-Localization

## What This Skill Produces

1. One or more **pseudo locales**: fake translations made by rule from the source text. They stay readable for the team and behave like a foreign language on screen.
   - `accent`: Latin letters replaced by accented look-alikes, text made longer, each string wrapped in `[` and `]`.
   - `rtl`: letters replaced by letters of a right-to-left script, with `dir="rtl"`, to test mirroring and mixed-direction text.
   - `cjk`: filler in wide characters without spaces, to test line breaking, line height and font fallback.
2. A **built preview** of the site or app in each pseudo locale.
3. A **defect list** from a structured review, each defect with its cause and its fix in the source.

A pseudo locale costs nothing and takes minutes. Every defect it shows would otherwise appear once per real language, after the translation was paid for.

## When To Use And When Not

Use it:
- Before the first translation order, as the acceptance test for "the site is ready".
- After a redesign or a new feature, before the next translation round.
- As a standing check in a build pipeline, to catch new hardcoded strings.

Do not use it:
- As a check of translation quality. It has no meaning to check.
- As proof that a real language will fit. It is an estimate. Real text can be longer or shorter.
- On a live site. Pseudo locales are for preview builds only and must never be published or indexed.

## The Unit Convention In Short

The script reads the kit format shared by the localization skills of this pack:

- A **unit** is one translatable piece (element text, attribute value or script string) with a stable **id**.
- In a kit file a unit is `<div class="u" data-l10n-id="..." data-l10n-type="..." data-l10n-hash="..." data-l10n-note="...">content</div>`.
- Protected parts are `<span class="l10n-dnt" translate="no">...</span>` (names, placeholders, addresses) and `<i class="l10n-ph" data-ph="1" translate="no"></i>` (an inline graphic).

The script changes only the text of each unit. Ids, hashes, tags and protected parts stay. The full convention is defined in the `i18n-foundation` skill. You do not need a kit to use this skill: the script also takes JSON strings files and whole HTML pages.

## What To Ask Or Find First

1. Where the strings are: a translation kit, JSON message files, or only HTML pages.
2. How a locale is built or switched on: a build script, a locale folder the framework loads, a query parameter.
3. Which real languages are planned. This picks the modes: any European language means `accent`. Arabic, Hebrew, Persian or Urdu means `rtl`. Chinese, Japanese or Korean means `cjk`.
4. Names that must stay unchanged (product names) if they are not already protected in the kit.
5. The key screens and states to review: pages, menus, dialogs, forms with errors, emails.

## Workflow

### 1. Choose Modes And Settings

| Planned languages | Mode | Settings |
|---|---|---|
| German, French, Spanish, Portuguese, Italian, Dutch, Polish, Russian and similar | `accent` | `--expand 0.35` as default. Add `--length-aware` when the interface has many short labels. |
| Arabic, Hebrew, Persian, Urdu | `rtl` | `--rtl-script hebrew` or `arabic`. Run `accent` as well. |
| Chinese, Japanese, Korean | `cjk` | Run `accent` as well. |
| Not decided yet | `accent` and `rtl` | Both cost the same. |

Why about 35 percent: translations from English into most European languages run longer, commonly by 15 to 35 percent for body text and far more for short labels. A one-word button can double. `--length-aware` models that: up to double for strings of 10 characters or less, tapering to the base value for long text.

Use the locale codes `qps` (accent), `qpr` (right-to-left) and `qpc` (wide characters). They belong to a range reserved for private use, so they cannot collide with a real language.

### 2. Generate The Pseudo Locale

From a translation kit:

```
python3 scripts/pseudo_localize.py --in l10n/en --out l10n/qps --mode accent --rename en=qps
python3 scripts/pseudo_localize.py --in l10n/en --out l10n/qpr --mode rtl --rename en=qpr
```

From JSON message files:

```
python3 scripts/pseudo_localize.py --in locales/en --out locales/qps --mode accent --length-aware --protect "Acme Health"
python3 scripts/pseudo_localize.py --in locales/en.json --out locales/qpr.json --mode rtl --skip-keys '^(id|slug|url)$'
```

From a single HTML page with no kit:

```
python3 scripts/pseudo_localize.py --in site/index.html --out preview/qps/index.html --mode accent
```

The script keeps tags, attributes, entities, placeholders (`{name}`, `{{name}}`, `${name}`, `%s`, `%(name)s`), URLs, email addresses and everything inside protected elements. Pass names that must survive with `--protect`. In JSON, use `--skip-keys` for values that are data, not text.

### 3. Build And Open The Preview

Load the pseudo locale the way a real one would be loaded. With the build of the `i18n-foundation` skill:

```
python3 build_locales.py --src site --config l10n/locales.json --out preview --locale qps --locale qpr
```

A locale that is not in the config is built as unpublished, with `noindex`. In a framework, add `qps` and `qpr` to the locale list of development builds only.

Serve the preview locally and open it at a phone width and a desktop width.

### 4. Review

Work through `references/review-checklist.md`. The short version, per screen:

1. **Text that is still plain source language** is hardcoded: it never went through the string system. (Protected names are the exception.)
2. **A missing `[` or `]`** means the string is cut off or was joined from pieces.
3. **Brackets in the middle of a sentence** (`[Ýöû ĥåṽé] 3 [îţéḿš]`) mean concatenation.
4. **Overflow, wrapping that breaks the layout, overlapping elements**: the container is too rigid for longer text.
5. **In `rtl`**: anything that did not flip (alignment, icons with direction, order of columns), and anything that flipped but should not have (logos, media controls, phone numbers).
6. **In `cjk`**: lines that do not break, clipped tall glyphs, fallback fonts.

Review the states too, not only the first paint: open menus and dialogs, submit an empty form to see errors, trigger the confirmation messages.

### 5. Record And Fix In The Source

For each defect write: screen, element, what is seen, cause, fix. Causes and fixes are in `references/defect-catalog.md`. Every fix goes into the source (markup, CSS, script), never into the pseudo files. Then export, generate and build again. The pseudo locale is regenerated from scratch each time. It is deterministic: the same input gives the same output.

### 6. Close

The site is ready for translation when a full review of each pseudo locale shows no hardcoded text, no cut or joined strings, and no layout break at phone and desktop width. Say what was not reviewed (emails, PDFs, rarely seen error states). Delete the preview or keep it out of deploys.

For automated checks of a pseudo build (source text left over, overflow in a real browser), see the `localization-verify` skill. A pseudo locale is the ideal input for its "no source text left" check, since every translatable string is visibly changed.

## Script

`scripts/pseudo_localize.py`. Python 3, standard library only. Reads and writes local files, sends nothing.

```
python3 scripts/pseudo_localize.py --in PATH --out PATH --mode accent|rtl|cjk
        [--expand 0.35] [--length-aware] [--no-brackets] [--rtl-script hebrew|arabic]
        [--lang TAG] [--dir ltr|rtl] [--rename A=B] [--protect TERM ...] [--skip-keys REGEX]
```

| Input | How it is treated |
|---|---|
| Kit `.html` files (contain `class="u"` units) | The content of each unit is changed. `lang` and `dir` of the file are set. State marks are removed. |
| `.json` files, flat or nested | Every string value is changed. Keys are not. Inline tags and placeholders in values are kept. |
| Other `.html` files | Text nodes and text attributes (`alt`, `title`, `placeholder`, `aria-label`, button values, description meta tags) are changed, outside protected elements. |
| A folder | Every `.html` and `.json` file in it (not recursive). `units.json` is skipped. |

## Rules That Must Hold

1. Pseudo text is generated, never edited by hand and never stored as a translation.
2. Tags, attributes, placeholders and protected text come out exactly as they went in.
3. Pseudo locales are never published: not in hreflang, the sitemap or the language menu, and always `noindex`.
4. A defect is fixed where it comes from, in the source, and the pseudo locale is generated again.
5. The review covers states, not only pages.
6. A clean pseudo run is a readiness signal, not a guarantee for every language. Say so in the report.

## Reference Files

- `references/review-checklist.md`: use during every review. Screen by screen checks for each mode, with a result table to fill in.
- `references/defect-catalog.md`: read when a defect is found. Symptom, cause and fix for each kind.
- `references/worked-example.md`: read to see a pseudo run on a small site and on a JSON strings file, with the defects it showed.

## Output Format

Report to the user:

1. Which pseudo locales were generated, from what, with which settings, and where the preview is.
2. Screens and states reviewed, and those not reviewed.
3. Defect table: screen, element, symptom, cause, fix, status.
4. Counts by kind: hardcoded strings, concatenation, truncation, overflow, mirroring.
5. Verdict: ready for translation, or the list of fixes that block it.

## Final Checklist

- [ ] Modes match the planned languages. `accent` was run in every case.
- [ ] The script reported the expected number of files and a plausible number of changed strings.
- [ ] Protected names, placeholders and links are intact in the output (spot check three strings).
- [ ] The preview was viewed at phone and desktop width.
- [ ] Menus, dialogs, form errors and confirmation messages were opened.
- [ ] Every plain source-language string on screen is explained: protected on purpose, or logged as hardcoded.
- [ ] Every string shows both brackets.
- [ ] For `rtl`: `dir="rtl"` is on `<html>` and the layout was checked against the mirroring list.
- [ ] Defects are fixed in the source and the run was repeated until clean.
- [ ] The preview is not deployed.

## Common Mistakes

- Running only the accent mode when a right-to-left language is planned. Mirroring defects are the expensive ones.
- Looking at the home page only. Hardcoded strings hide in error messages, empty states and emails.
- Fixing overflow by shortening the pseudo text or lowering `--expand`. The real language will not be shortened.
- Giving every button a fixed width "that fits". Let content size the control and let rows wrap.
- Treating a name that stayed in Latin letters as a defect. Check whether it is protected on purpose.
- Committing pseudo kits as if they were translations, or leaving `qps` in the production locale list.
- Reading a clean run as proof for Chinese or Arabic when only `accent` was run.
