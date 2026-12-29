---
name: i18n-foundation
description: Makes a website localization-ready before any translation is bought. Gives every translatable string a stable id, puts all locale facts (language code, direction, path prefix, name, local prices and fixed values, published flag) in one config file, and builds every language from one source with language-prefixed URLs, lang and dir on html, hreflang, canonical, link rewriting, sitemap entries and per-locale layout overrides kept in config. Ships a working build for static HTML sites and maps the same ideas to framework i18n libraries. Use when the user says "make my site multilingual", "add a second language", "prepare the site for translation", "set up i18n", "add hreflang", "add /de/ or /ar/ pages", "internationalize this site", "why does my translated site break when the English changes", or before a first translation project starts.
license: MIT
---

# i18n Foundation

## What This Skill Produces

A site that can take any number of languages without copying pages by hand:

1. A locale config file, one place for every fact that differs per language.
2. Source pages where every translatable string is a unit with a stable id.
3. Script strings moved out of the code into a strings file with ids.
4. A build step that writes every locale from the single source: translated text placed by id, `lang` and `dir`, links kept inside the locale, canonical, hreflang, per-locale values and layout overrides, sitemap entries.
5. A written list of what is never translated.

For a static HTML site the scripts in `scripts/` do this as they are. For a framework site the same decisions are mapped to the i18n library of the framework (see `references/framework-mapping.md`).

## When To Use And When Not

Use it when a site will get a second language, when an existing multilingual site was made by copying pages, or when translated pages drift every time the source changes.

Do not use it for:
- Translating the content itself. This skill prepares the ground. A translator, an agency or an AI translator fills the kit.
- Right-to-left layout work beyond setting `dir` (see the `rtl-ltr-bidi` skill).
- Building the visible language menu (see the `language-switcher` skill).
- Native apps. The unit and config ideas carry over, the scripts do not.

## The Unit Convention

All localization skills in this pack share one convention. Full definition: `references/unit-convention.md`. Short form:

- A **unit** is one translatable piece: the inner HTML of the lowest element that has its own text (`text`), one attribute value such as `alt` or a meta description (`attr`), or one string of a scripts strings file (`js`).
- Every unit has an **id**. Explicit: `data-l10n-id="hero.title"` on the source element. Derived when there is none: `<group>.<kind>.<first-words>.<hash4>`, for example `pricing.h1.pricing.6518`.
- Every unit has a **hash** of its source text (8 hex characters). It tells when the source changed after a translation was made.
- A **kit** is a folder of small HTML files, one folder per locale. Each unit is `<div class="u" data-l10n-id="..." data-l10n-type="..." data-l10n-hash="..." data-l10n-note="...">content</div>`.
- Parts that must stay as they are sit in `<span class="l10n-dnt" translate="no">`. An inline graphic is `<i class="l10n-ph" data-ph="1" translate="no"></i>`.

## What To Ask Or Find First

Find these in the repository before asking. Ask only for what the files do not show.

1. Stack: plain HTML files, a static site generator, or a framework with routing. Which build and deploy steps exist.
2. Source language and the languages planned, with region where it matters (`pt-BR` or `pt-PT`, `zh-Hans` or `zh-Hant`). Is any of them right-to-left (Arabic, Hebrew, Persian, Urdu).
3. URL plan. Default: source language at the root, every other language under a path prefix (`/de/`, `/ar/`). Ask only if the user wants subdomains or separate domains.
4. What must never be translated: company and product names, model codes, legal names, email addresses.
5. What differs per market without being translation: prices and currency, phone numbers, addresses, legal pages, offers that exist in one market only.
6. Where the text lives: HTML, script files, JSON, a CMS, email templates, images with text.
7. Which pages are in scope for the first language.

## Workflow

### 1. Take Stock Of The Text

List every place that shows text to a visitor: page bodies, `<title>` and meta tags, `alt`, `title`, `placeholder`, `aria-label`, form button values, strings built in scripts, error messages, emails sent by forms, PDF downloads, images with text in them. Mark each as in scope or out. Images with text and PDFs need their own source files. Say so now, they are the usual surprise at the end.

### 2. Write The Locale Config

Create `l10n/locales.json` from `assets/locales.example.json`. Key by key reference: `references/locale-config.md`.

Decisions and defaults:
- `lang`: a BCP 47 tag. Use the short form (`de`) unless two regional versions will exist.
- `dir`: `rtl` for right-to-left languages, else `ltr`. Never infer direction in page code, read it from here.
- `path`: empty for the source language, the lowercase language key for the others.
- `published`: `false` until the locale has passed its checks. Unpublished locales can be built for preview. They get `noindex` and stay out of hreflang and the sitemap.
- `values`: prices, phone numbers and other fixed values that are swapped, not translated.
- `layout`: differences in what a locale shows (`remove`, `replace`, `css`).
- `dnt`: names and codes that are never translated.

### 3. Make Every String A Unit

For static HTML the extractor finds units on its own. Help it:

- Put loose text in its own element. `<div>Text <p>more</p></div>` becomes one large unit and the export warns about it.
- Give an explicit `data-l10n-id` to strings that will be reworded often (headlines, calls to action). The translation then survives the rewording and is flagged as stale instead of lost.
- Wrap repeated parts (header, footer) in an element with `data-l10n-group="shared-nav"`. A group whose name starts with `shared` gets the same ids on every page, so it is translated once.
- Split a long page into kit files with `data-l10n-group="pricing-table"` on sections.
- Add `data-l10n-note="..."` where a translator needs context: where the string shows, a length limit, who is addressed.
- Mark what must not be touched with `translate="no"` (or class `notranslate`, or `data-l10n-skip`).
- Never build a sentence from pieces in markup or code. One sentence, one unit, with placeholders for the variable parts.

### 4. Move Script Strings Out Of The Code

Text that scripts show must not live in the script as bare literals.

1. Load `assets/t-helper.js` before the other scripts.
2. Replace each literal with a call that carries a fixed id and the source text: `t('form.sent', 'Thank you. Your message is on its way.')`. Variables go in as placeholders: `t('cart.total', 'Total: {amount}', {amount: sum})`. Counts use the plural helper: `tp('cart.items', n, '{n} item', '{n} items')`.
3. Collect them: `python3 scripts/extract_js_strings.py --out site/assets/strings.json site/assets/*.js`. The script also lists quoted sentences that are not inside a helper call, as candidates still hardcoded.
4. List the strings file under `strings` in the config. The build then writes the translated strings into each page as `window.L10N_STRINGS`.

Never join translated fragments with `+`. Word order differs between languages. Dates, numbers and currency are formatted with `Intl` for the page language, not by hand.

### 5. Export, Translate, Apply

1. `python3 scripts/kit_export.py --src site --config l10n/locales.json` writes the source kit to `l10n/<source>/` and `l10n/MANIFEST.md` with file, unit and word counts.
2. The kit goes to translation. How to brief translators and how the round trip works is the subject of the `translation-kit-html` skill. To see layout problems before paying for translation, see the `pseudo-localization` skill.
3. `python3 scripts/kit_apply.py --config l10n/locales.json --locale de --from returned/de` places the returned translations by id into `l10n/de/` and reports new, stale, refused and orphaned units.

### 6. Build Every Locale From The One Source

`python3 scripts/build_locales.py --src site --config l10n/locales.json --out dist --sitemap --strict`

For each page of each locale the build places translations by id, sets `lang` and `dir`, rewrites internal page links to stay inside the locale, makes asset links root-absolute, points language links (`<a hreflang="de">`) at the same page in that language, sets canonical and `og:url`, writes the hreflang set, swaps `values`, applies `layout`, and injects script strings. A unit without a translation keeps the source text and is reported. With `--strict` that fails the build.

Translated pages are build output. Never edit them by hand. Any fix goes into the source page, the kit or the config, then the build runs again.

### 7. Wire The Build Into Release

- Run the build after every change to a source page, to a kit, or to the config. A changed source page with an old translated page is the most common defect of multilingual sites.
- Add `kit_export.py --check` to the release steps. It fails when the source changed and the kit was not exported again.
- Add every new locale folder to the deploy step and to the sitemap. A deploy that lists folders by name will not pick up `/de/` on its own.
- A deploy that only uploads does not delete. When a page is removed from the source, remove its copies in every locale on the server as well.
- If old language URLs exist (for example a retired language code), redirect them to the new prefix.

### 8. Verify, Then Publish

Run the build with `--strict`, then check the result (see the `localization-verify` skill for automated checks in files and in a browser). A person who reads the language must look at the pages before `published` is set to `true`. Automated checks find missing and broken things. They do not judge wording.

## Scripts

All scripts are Python 3, standard library only, and send nothing over the network. Paths are arguments.

| Script | What it does | Command line |
|---|---|---|
| `scripts/l10n_units.py` | Shared extractor and helpers. Imported by the others, not run. | n/a |
| `scripts/extract_js_strings.py` | Collects `t('id', 'text')` and `tp(...)` calls into a flat JSON strings file. Lists possible hardcoded strings. | `python3 scripts/extract_js_strings.py --out site/assets/strings.json [--fn t] [--check] FILES` |
| `scripts/kit_export.py` | Writes the source kit and the manifest. `--check` fails when the kit is out of date. | `python3 scripts/kit_export.py --src site --config l10n/locales.json [--json] [--check]` |
| `scripts/kit_apply.py` | Places returned translations into the kit of a locale by id. Re-syncs after source changes. | `python3 scripts/kit_apply.py --config l10n/locales.json --locale de [--from PATH ...] [--write-delta DIR] [--check]` |
| `scripts/build_locales.py` | Builds the source locale and every target locale into an output folder. | `python3 scripts/build_locales.py --src site --config l10n/locales.json --out dist [--locale KEY ...] [--sitemap] [--strict] [--strip-markers] [--report FILE] [--check]` |

`kit_export.py`, `kit_apply.py`, `build_locales.py` and `l10n_units.py` also ship with the `translation-kit-html` skill. The copies are identical. If you change one, change both.

## Rules That Must Hold

1. One source. Every locale is generated from the source pages. No locale has pages of its own.
2. One config. Language code, direction, path, name, values, layout differences and the published flag live in the locale config and nowhere else.
3. Ids are stable. An id never gets reused for a different meaning. A reworded string keeps its explicit id and is flagged stale.
4. Layout differences per language live in config (`layout`), never in translated files. A translated file holds text only.
5. Links inside a locale stay inside it. Only language links leave.
6. Every page names its own language (`lang`, `dir`), its own canonical URL, and the full hreflang set, the same set on every version, with `x-default`.
7. An unpublished locale is never indexable and never linked from hreflang, the sitemap or the language menu.
8. Names, codes, placeholders, URLs and email addresses are never translated (`references/never-translate.md`).
9. Prices and other market values are swapped from `values`, not typed by translators.

## Reference Files

- `references/unit-convention.md`: read before writing or reading kit files, and when ids behave in a way you do not expect.
- `references/locale-config.md`: read when writing or changing the locale config, or when adding markers to source pages.
- `references/framework-mapping.md`: read when the site is not plain HTML. Maps each idea to common frameworks and generators.
- `references/never-translate.md`: read when deciding what is protected, swapped or left out.
- `references/worked-example.md`: read to see the whole flow on a three page site in English, German and Hebrew. The site is in `assets/example-site/`.

## Output Format

Report to the user in this order:

1. What was set up: config path, kit folder, build command, where output goes.
2. Counts from the manifest: files, units, words, repeated units.
3. What is not covered and needs its own handling (images with text, PDFs, emails, third-party widgets).
4. The never-translate list as configured.
5. Open decisions: regional variants, market values not yet supplied, pages left out.
6. The exact commands for the next change: edit source, export, apply, build, verify.

## Final Checklist

- [ ] `l10n/locales.json` exists, every planned locale has `lang`, `dir`, `path`, `name`, `published`.
- [ ] No two locales share a path prefix.
- [ ] The export runs without errors and its warnings were read.
- [ ] No sentence is built from pieces. Script strings go through the helper with fixed ids.
- [ ] `kit_export.py --check` passes after the last source edit.
- [ ] The build with `--strict` passes for every published locale.
- [ ] Each built page has the right `lang` and `dir`, a canonical to itself, and the full hreflang set.
- [ ] Internal links on a locale page open pages of the same locale.
- [ ] Unpublished locales are `noindex` and absent from hreflang and the sitemap.
- [ ] New locale folders are in the deploy step and in the sitemap.
- [ ] A reader of each language has looked at the built pages before publishing.

## Common Mistakes

- Copying the source pages into a language folder and translating the copies. The copies go stale with the first source edit.
- Fixing a typo in a built page. The next build removes the fix. Fix the kit.
- Hiding a section for one language inside the translated file. Put it in `layout.remove`.
- Leaving prices to translators. They are market facts, set them in `values`.
- Hreflang that lists a language on some versions only. Search engines ignore a set that is not mutual.
- Publishing a locale by linking to it before its checks pass.
- Language names in the menu translated into the page language. Each language is named in itself ("Deutsch", not "German") and marked `translate="no"`.
- Using a flag as the only label for a language. Languages are not countries.
- Assuming a deploy removes files. Old pages of a locale stay online until someone deletes them.
- Forgetting text outside the pages: form emails, error states, the 404 page, cookie notices from third-party scripts.
