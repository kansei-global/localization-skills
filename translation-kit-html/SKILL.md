---
name: translation-kit-html
description: Exports the content of a website as translation-ready HTML segment files and brings the translated files back. Each translatable element becomes one unit with a stable id, a context note, protected do-not-translate spans, a source hash and a word count, listed in a manifest, usable in any CAT tool or by an AI translator. Covers id stability when the source changes (stale, new and orphaned units), placeholders, inline tags, attributes such as alt, aria-label and meta descriptions, and what to leave out. Ships working export, apply and build scripts for static HTML sites. Use when the user says "prepare my site for translation", "export the text for the translators", "make a translation kit", "send this to the agency", "how many words is my site", "import the translated files", "the English changed, what needs retranslating", or "translate my site with AI without breaking the HTML".
license: MIT
---

# Translation Kit HTML

## What This Skill Produces

1. A **source kit**: a folder of small standalone HTML files that hold every translatable string of the site, one unit per element, in reading order.
2. A **manifest**: files, what each covers, unit and word counts, repeated units, protected terms.
3. A **translator brief** filled in for the project (`assets/translator-brief.md`).
4. A **target kit** per language, kept in step with the source: translated units, units still to translate, units whose source changed.
5. A **delta kit** when the source changes: only the units that need work.
6. Built pages with the translations placed by id.

## When To Use And When Not

Use it when site content goes out for translation, to a person, an agency or an AI translator, and has to come back into the pages without anyone pasting text by hand.

Do not use it when:
- The site already keeps its text in message files (JSON, PO, XLIFF) that translators can take as they are. Send those. This kit is for text that lives in HTML.
- The text lives in a CMS with its own translation export. Use that.
- You want to test layout before translating. See the `pseudo-localization` skill.
- You need a translation memory file from an existing bilingual site. See the `sentence-level-tmx` skill.

## The Unit Convention In Short

Shared by the localization skills of this pack. Full text: `references/unit-convention.md`.

- A **unit** is the inner HTML of the lowest element with its own text (`text`), one attribute value (`attr`), or one script string (`js`).
- **Id**: `data-l10n-id` from the source element when it has one (survives rewording), else derived as `<group>.<kind>.<first-words>.<hash4>` (changes with the text).
- **Hash**: 8 hex characters of the source text. Tells whether a translation still matches its source.
- **Kit unit**: `<div class="u" data-l10n-id data-l10n-type data-l10n-hash data-l10n-note>content</div>`. Target kits add `data-l10n-state="new"` or `"stale"`.
- **Protected**: `<span class="l10n-dnt" translate="no">` around names, placeholders, URLs and addresses. `<i class="l10n-ph" data-ph="1" translate="no"></i>` stands for an inline graphic.

## What To Ask Or Find First

1. Where the source pages are and which are in scope.
2. Source language and target languages.
3. Who translates and with what: a CAT tool (ask which), a spreadsheet, an AI model. This decides the hand-off format (HTML kit or `units.json`).
4. Names and terms that stay untranslated. An approved glossary if one exists (see the `term-rules` skill).
5. Values that differ per market (prices, phone numbers). They are not for translators.
6. Whether a locale config exists. If not, create a minimal one from `assets/locales.example.json`: `source`, `dnt`, and one entry per language.
7. Length limits known to the design: button widths, title length, meta description length.

## Workflow

### 1. Prepare The Source

Read `references/source-preparation.md` and fix what it lists before the first export. In short:

- Each sentence in its own element. No loose text next to paragraphs.
- No sentence split across elements or built in script from pieces.
- Stable ids (`data-l10n-id`) on strings that are reworded often.
- Repeated header and footer wrapped in `data-l10n-group="shared-..."`.
- `translate="no"` on what must be left alone.
- Context notes (`data-l10n-note`) on short and ambiguous strings. A single word such as "Home", "Order" or "Save" cannot be translated without knowing where it shows.

### 2. Export

```
python3 scripts/kit_export.py --src site --config l10n/locales.json --json
```

Read the output:
- `ERROR` lines stop the export: an explicit id used twice on a page, or the same id with two different texts.
- `WARN ... contains block elements` means loose text. Fix the source and export again.
- Open two or three kit files in a browser. Each unit shows its id and note above the text. Check that units are whole sentences and that names are highlighted as protected.

Read the manifest. Report file, unit and word counts to the user. Words are counted on visible source text. A tool with a translation memory will bill fewer words where units repeat.

### 3. Decide What Is Left Out

Leave out, by config (`pages`, `exclude`) or by `translate="no"`:
- Pages a market does not get, drafts, test pages.
- Code samples, legal entity names, addresses that stay as they are.
- Text owned by others and quoted word for word.
- Language names in the language menu.

Do not leave out: `<title>`, meta description, Open Graph texts, `alt`, `aria-label`, `placeholder`, button values, error and confirmation messages. They are extracted as units. Check they are there.

### 4. Hand Off

Fill in `assets/translator-brief.md` and send it with the kit and the manifest.

- **CAT tool** (for example memoQ, Trados Studio, Phrase, Smartcat, OmegaT): send the `.html` files. See `references/cat-tools-and-ai.md` for filter settings that keep ids and protected spans intact.
- **AI translator**: send `units.json` in batches, one file or group per request, with the brief as instructions. Ask for a JSON object of id to translated content. Rules for prompts and for checking the answer are in `references/cat-tools-and-ai.md`.
- **Person without tools**: the HTML files open in a browser and in a word processor, but editing HTML by hand is error-prone. Prefer a JSON or spreadsheet round trip made from `units.json`.

An AI translation is a draft. For anything a company publishes under its name, plan a review by a person who reads the language. Legal pages need a qualified reviewer.

### 5. Apply What Comes Back

```
python3 scripts/kit_apply.py --config l10n/locales.json --locale de --from returned/de
```

`--from` takes kit `.html` files or `.json` files of id and content, in any mix. File names do not matter, ids do. Each unit is checked and placed into `l10n/de/`. Read the report:

| Line | Meaning | What to do |
|---|---|---|
| `REFUSED` | A placeholder, protected text or graphic marker is missing or changed, the unit is empty, or it holds a script tag. The previous content is kept. | Send the unit back with the reason. Do not repair meaning yourself unless you read the language. |
| `WARN inline tags differ` | A `<strong>` or `<a>` was dropped or added. | Check the unit. Sometimes right, often a slip. |
| `SAME AS SOURCE` | Translation equals the source text. | Confirm it is meant (a slogan kept in the source language) or send back. |
| `NEW` | No translation yet. | Send out. |
| `STALE` | The source changed after this translation was made. | Send out for update. |
| `ORPHAN` | The id no longer exists in the source. Dropped. | Nothing, unless the count is large. Then a derived id changed in bulk, see step 7. |

The exit code is 1 when anything was refused.

### 6. Build And Check

```
python3 scripts/build_locales.py --src site --config l10n/locales.json --out dist --locale de --strict
```

The build finds each unit again in the source page and replaces it by id. `--strict` fails on missing or stale units. Built pages are output. Fixes go into the kit, never into the built page. For checks of the result see the `localization-verify` skill. For the config keys and what else the build writes (links, hreflang, `lang`, `dir`) see the `i18n-foundation` skill.

### 7. When The Source Changes

After any edit to a source page:

```
python3 scripts/kit_export.py --src site --config l10n/locales.json
python3 scripts/kit_apply.py --config l10n/locales.json --locale de --write-delta out/delta-de
```

- A reworded unit with an **explicit id** keeps its translation and becomes `stale`.
- A reworded unit with a **derived id** gets a new id. The old one is an orphan, the new one is `new`. The old translation is still in the translator's memory, so the retranslation is usually a quick confirmation.
- `out/delta-de/` holds kit files with only the new and stale units, in source text. Send these, not the whole kit.
- Apply the returned delta with `--from` as before.

Add `kit_export.py --check` to the release steps. It exits 1 when the source changed and the kit was not exported again. Details and edge cases: `references/id-stability.md`.

## Scripts

Python 3, standard library only. Nothing is sent over the network. Paths are arguments.

| Script | What it does | Command line |
|---|---|---|
| `scripts/kit_export.py` | Writes the source kit, the manifest and optionally `units.json`. | `python3 scripts/kit_export.py --src SITE --config LOCALES_JSON [--out DIR] [--manifest FILE] [--json] [--check]` |
| `scripts/kit_apply.py` | Checks returned translations and places them by id into the kit of a locale. Re-syncs the target kit with the source kit. Writes a delta kit. | `python3 scripts/kit_apply.py --config LOCALES_JSON --locale KEY [--from PATH ...] [--write-delta DIR] [--forbid TEXT] [--check]` |
| `scripts/build_locales.py` | Builds pages for each locale from the source pages and the kits. | `python3 scripts/build_locales.py --src SITE --config LOCALES_JSON --out DIR [--locale KEY ...] [--strict] [--sitemap] [--check]` |
| `scripts/l10n_units.py` | Shared extractor. Imported by the others. | n/a |

The same four files ship with the `i18n-foundation` skill. The copies are identical.

## Rules That Must Hold

1. One unit per element, one sentence or label per unit. Never half a sentence.
2. Ids are never edited by translators and never reused for another meaning.
3. Protected text comes back character for character. It may move within the sentence.
4. Placeholders come back exactly as often as in the source. A plural form may drop one, never add one.
5. Attribute and script units hold no tags.
6. The export is repeatable: the same source gives the same kit, byte for byte.
7. The kit of a target locale always has the same set of ids as the source kit. Apply keeps it that way.
8. Nothing a translator returns is placed without the checks. A refused unit keeps its previous content.
9. Translated files hold text only. Layout and market differences are config.

## Reference Files

- `references/unit-convention.md`: read before writing or parsing kit files.
- `references/source-preparation.md`: read before the first export and when units look wrong.
- `references/id-stability.md`: read when the source changed, when many orphans show up, or when choosing between explicit and derived ids.
- `references/cat-tools-and-ai.md`: read before handing the kit to a CAT tool or an AI translator.
- `references/worked-example.md`: read to see a small kit go out and come back in German and Hebrew.
- `assets/translator-brief.md`: fill in and send with every kit.
- `assets/locales.example.json`: starting point for the config.

## Output Format

Tell the user:

1. Where the kit and manifest are, and the totals: files, units, words, repeats.
2. What was left out and why.
3. Warnings from the export that need a source fix.
4. After apply: counts of applied, new, stale, refused, orphans, with the refused units listed with reasons.
5. What a person still has to do: review by a reader of the language, legal review, decisions on units identical to the source.

## Final Checklist

- [ ] Export runs with no errors. Warnings were fixed or accepted with a reason.
- [ ] Spot check in a browser: units are whole sentences, names are protected, notes make sense.
- [ ] Title, meta description, alt texts, placeholders, button values and script messages are in the kit.
- [ ] The brief is filled in and names the protected terms and the length limits.
- [ ] Apply reports zero refused units, or each refused unit went back with its reason.
- [ ] No unit is `new` or `stale` for a locale that is to be published.
- [ ] The strict build passes.
- [ ] A reader of the language has seen the built pages, not only the kit.

## Common Mistakes

- Sending whole pages to translators. They return pages with broken tags, changed links and translated class names.
- Splitting a sentence at an inline tag to "save" markup. Word order changes between languages. Keep the tag inside the unit.
- No context for one-word units. "Open" as a verb and as a state are different words in most languages.
- Translating the kit of last month. Export first, always.
- Applying returned files by copying them over the old ones. Ids that the source dropped then come back from the dead. Use the apply script.
- Treating `SAME AS SOURCE` as fine without looking. It is the usual sign of a skipped unit.
- Letting an AI translator see the protected spans as optional. State in the prompt that they must be kept, then check.
- Counting words on the built page instead of the kit. Navigation and footers repeat on every page and inflate the count.
