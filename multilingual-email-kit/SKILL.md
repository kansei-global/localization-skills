---
name: multilingual-email-kit
description: Produces one set of transactional and nurture emails in several languages from a single source, with one HTML template that holds keys, one string file per language, protected merge fields and do-not-translate tokens, a subject and preheader per language, right-to-left email markup, links that keep the recipient in their own language, a plain-text part, an index of every email with its trigger and language, and preview pages for a native reader. Includes a standard-library build script. Use when the user says "translate our emails", "localize the welcome sequence", "our order confirmation needs to go out in German and Arabic", "RTL email template", "Hebrew email looks broken in Outlook", "one email template for all languages", "email strings for translation", or wants to add a language to existing automations.
license: MIT
---

# Multilingual Email Kit

## What This Skill Produces

A small, reviewable email project in which the design exists once and the words exist once per language:

- `layout.html`: one shared shell (wrapper tables, footer) with placeholders for language, direction, alignment and font stack.
- `bodies/<email-id>.html`: one body fragment per email, holding keys instead of text.
- `strings/<lang>.json`: one file per language with every string, including subject and preheader.
- `emails.json`: the index of all emails (id, type, trigger, delay), the link map, and the list of tokens that must never be translated.
- Built output per language: an HTML part and a plain-text part for every email.
- `index.html`: a preview page that shows every email in every language side by side, for a native reader.
- `email-index.csv`: one row per email and language, to load into the sending tool or hand to whoever configures it.

The included script `scripts/build_emails.py` does the build and the mechanical checks. The translation itself and the reading of each language are human work, or AI drafts that a native reader approves.

## When To Use, And When Not

Use it when:

- A set of emails (order confirmations, password resets, onboarding, follow-ups, reminders, newsletters with fixed structure) must exist in two or more languages.
- A language is being added to automations that already run in one language.
- An RTL language (Hebrew, Arabic, Persian, Urdu) is being added and the existing template was built for left-to-right only.
- Translations were pasted into copies of the HTML and the copies have drifted apart.

Do not use it for:

- A single one-off email in one language.
- Emails written from scratch per market by local marketers who want different content, not the same content translated. Give them the layout and the RTL rules only.
- Deciding which language a contact gets. That is a data question (see step 2), not a template question.

## What To Ask Or Find First

1. The list of emails: for each one, what triggers it, how long after the trigger, and whether it is transactional or marketing. If the emails already exist in a sending tool, export them.
2. Source language and target languages, with region where it matters (`pt-BR` and `pt-PT` are different files).
3. The sending tool and its merge field syntax (`{{first_name}}`, `*|FNAME|*`, `%recipient.name%` and so on). Collect the exact list of fields in use.
4. Where the recipient's language is stored. If no field holds it, stop and solve that first: the kit is of no use if the automation cannot pick a language.
5. Names that stay in the source script: company, products, plan names, feature names. This becomes the do-not-translate list.
6. The site URL pattern per language (`/de/pricing`, `de.example.com`, `?lang=de`), and which pages exist in which languages.
7. Who reads each language before sending. One named native reader per language.
8. Legal footer requirements per market (sender address, unsubscribe wording). Ask the owner. Do not invent legal text.

## Workflow

### 1. Inventory The Emails

List every email in `emails.json`. Give each a stable id in lowercase with hyphens (`order-confirmation`, `trial-day-3`). Record `type`, `trigger` and `delay`. The id becomes the file name in every language, so never translate or renumber it later.

Remove duplicates now. Two emails that differ by one sentence should be one body with one extra key, or two ids that share most keys through `shared`.

### 2. Decide How Language Is Chosen

Write down, in the project notes, the rule the automation uses:

- Preferred: an explicit language field on the contact, set by the site language at signup or by the account setting.
- Fallback when the field is empty: the source language. State this default in writing.
- Do not guess language from country or from the name. A contact in Switzerland may read German, French or Italian.

Each email then exists as one version per language, and the automation branches on the field. The CSV index lists the versions to create.

### 3. Split Design From Words

Move the existing HTML into `layout.html` (shell) and `bodies/<id>.html` (content). Replace every piece of human-readable text with a key:

```html
<p style="margin:0 0 16px 0;">[[t:greeting]]</p>
<p style="margin:0 0 16px 0;"><a href="[[url:account]]">[[t:cta]]</a></p>
```

Rules for keys:

- One key per sentence or short paragraph. Do not split a sentence across keys, because word order differs between languages.
- Keep a sentence and its inline formatting in one string: `"Delivery by <b>{{delivery_date}}</b>."` Only simple inline tags (`b`, `strong`, `em`, `i`, `a`, `br`, `span`) belong inside strings.
- Text used by several emails (sign-off, footer, legal line) goes under `shared`.
- `subject` and `preheader` are keys of every email. They are translated like the rest and never left in the source language.
- Alt text of images is a key too.
- Do not build sentences from fragments plus a merge field in the template ("You have" + count + "items"). Put the whole sentence with the field in one string, so translators can move the field.

### 4. Write The Source Strings

Fill `strings/<source-lang>.json`. Each file starts with `_meta`:

```json
"_meta": {"lang": "he", "dir": "rtl", "lang_path": "he/", "font_stack": "Arial, Helvetica, sans-serif"}
```

`lang_path` is what the link map inserts into URLs for this language. Use `_meta.links` to override a single link when a page has a different address or does not exist in that language.

### 5. Protect What Must Not Change

Before any translation starts:

- List merge fields. They pass through the build untouched, and the script reports any string whose fields differ from the source.
- List do-not-translate tokens in `emails.json`. The script reports a translation that lost a token.
- Tell translators, in writing, that keys, `{{...}}` fields, `[[...]]` placeholders and tags are not text.

A merge field may need a different position, or a different grammatical form around it, in the target language. Moving it is fine. Deleting, renaming or translating it is not.

### 6. Translate

Give translators or the drafting model the source JSON, the do-not-translate list, the glossary and the tone rules. Ask for the same JSON structure back. Read `references/translator-brief.md` for a brief you can hand over as is.

Points that are specific to email:

- Subject lines are written, not translated word for word. Give the translator the goal of the email and the length limit (the script warns above 60 characters for subjects and 110 for preheaders, both adjustable).
- Greetings with a name are risky in languages where the form changes with gender or case (for example Hebrew, Arabic, Russian, Polish, Czech). Prefer a greeting that works without inflecting the name, or a neutral greeting with no name.
- Formal or informal address is one decision per language for the whole set. Record it.
- Dates, prices and numbers inside merge fields come from the sending system. Check what format it sends per language, and fix it there, not in the string.

### 7. Build

```
python3 scripts/build_emails.py --project <project-folder> --out <output-folder>
python3 scripts/build_emails.py --project <project-folder> --out <output-folder> --strict
```

The script writes `<lang>/<id>.html`, `<lang>/<id>.txt`, `index.html` and `email-index.csv`, and prints warnings. With `--strict` any warning gives exit code 1, which suits a pre-send gate. `--only-lang he,de` limits the build. A missing translation falls back to the source text with a warning, so a hole is visible in the preview instead of producing an empty paragraph.

Try it first on the sample: `python3 scripts/build_emails.py --project assets/sample --out /tmp/email-preview`.

### 8. Make RTL Work

Read `references/rtl-email.md` before building for any right-to-left language. The short version:

- Set `dir="rtl"` and `lang` on `<html>` and again on the outer tables, because some clients drop the `<html>` and `<body>` attributes.
- Set alignment twice on text cells: the `align` attribute and `text-align` in the inline style. The layout uses `[[align]]` and `[[align_end]]` so the same template serves both directions.
- Never hardcode `left` or `right` in the template for anything that should mirror. Padding on one side, icons beside text and two-column rows all need the same treatment.
- Wrap left-to-right runs inside RTL text (brand names, order numbers, URLs, phone numbers) in `<span dir="ltr">`. In RTL languages the script does this for every do-not-translate token.
- Punctuation at the end of a line that ends in a Latin word, and a merge field whose value may be in either script, are the two usual sources of scrambled lines. Test with real values in both scripts.

### 9. Choose Fonts That Arrive

Most mail clients ignore web fonts. Decide the font stack per language from fonts that exist on the recipient's device, and treat any web font as an optional extra:

- Put the fallback stack in `_meta.font_stack` per language. A stack tuned for Latin text may fall back to a poor face for Hebrew, Arabic, Thai, Chinese, Japanese or Korean.
- Check that the first font in the stack has glyphs for the language. A missing glyph shows as a box or switches font mid-word.
- Raise line height for scripts with tall or stacked marks (Arabic, Thai, Devanagari). Start at 1.6 to 1.8 and check with a native reader.
- Do not letter-space Arabic. Do not use all caps as a style in scripts with no case.
- Never put translated text in images. If a button or banner is an image, it needs one image per language and alt text per language.

See the `multi-script-typography` skill for script-by-script guidance.

### 10. Keep Links In The Recipient's Language

Every link is a name in `emails.json` and resolves per language:

```json
"links": {"pricing": "https://example.com/{lang_path}pricing"}
```

- A German email links to the German page. If that page does not exist, override the link in `_meta.links` for that language and make the choice deliberately: the source-language page, or a different page that does exist.
- Unsubscribe and preference pages must exist in every language you send. A translated email that ends on a source-language unsubscribe page is the most common break in the chain.
- Reply-to addresses: confirm that someone can answer replies in each language, or say in the email which language replies are handled in.
- If tracking parameters are added, add them in the link map so all languages match.

### 11. Check The Plain-Text Part

The script writes a `.txt` file per email: paragraphs as lines, list items with a hyphen, links as `label: URL`. Read it once per language. Plain text has no direction markup at all, so in RTL languages keep URLs on their own line and avoid mixing scripts in one line where you can.

### 12. Review With A Native Reader

Send the reviewer the output folder and ask them to open `index.html`. They read every email as a recipient: subject, preheader, body, footer, plain text. They report by email id and key, and corrections go into `strings/<lang>.json`, never into the built HTML. Rebuild and resend the preview.

### 13. Test Before Sending

Follow `references/test-routine.md`: build with `--strict`, send real tests to real inboxes per language, click every link, and check the automation picks the right language for a test contact of each language. A preview in a browser is not a test of a mail client.

### 14. Load Into The Sending Tool

Use `email-index.csv` as the worklist: one row per version to create. Paste the built HTML and text, set the translated subject and preheader, and connect each version to the language condition. Record in the project notes which rows are loaded and live. Do not report a language as done because the files exist; it is done when a test contact in that language received every email.

## Rules That Must Hold

1. The built HTML is never edited by hand. Every change goes through the template or a string file.
2. Every language has every key. A fallback to source text is a defect to fix, not a feature.
3. Merge fields and tags in a translation equal those of the source string, in any order.
4. Do-not-translate tokens appear in the translation exactly as in the source.
5. Subject and preheader exist per language and are within the length limits you set.
6. Direction and alignment come from `_meta`, never from literals in the template.
7. No link in a translated email leads to a page in another language unless that was decided and recorded.
8. No text in images without a per-language image and alt text.
9. No language goes live without a native reader's approval and a real inbox test.
10. The script reads and writes local files only. Sending is done in the sending tool, by a person.

## Output Format

Report to the user in this shape:

```
Emails: 14 ids x 4 languages = 56 versions
Built: 56 HTML, 56 text, 0 warnings (strict)
Reviewed by a native reader: en, de. Waiting: he, ar
Inbox tests: en, de done in Gmail web, Outlook desktop, iOS Mail. he, ar not yet
Loaded in the sending tool: 0 of 56
Open decisions: greeting form in Arabic, German page for "returns" does not exist
```

State what was checked and what was not. A build with no warnings says the structure is intact. It says nothing about the quality of the wording.

## Final Checklist

- [ ] Every email has an id, type, trigger and delay in `emails.json`.
- [ ] The rule for choosing a contact's language is written down, including the fallback.
- [ ] No human-readable text is left in `layout.html` or `bodies/`.
- [ ] Each language file has `_meta` with `lang`, `dir`, `lang_path` and `font_stack`.
- [ ] Build passes with `--strict`.
- [ ] RTL versions: direction on `<html>` and tables, alignment on cells, LTR runs wrapped, checked in at least one desktop and one mobile client.
- [ ] Links per language open pages in that language, including unsubscribe.
- [ ] Plain-text part read once per language.
- [ ] Native reader approved each language from the preview index.
- [ ] Real inbox test per language, with merge fields filled by real data.
- [ ] Legal footer text confirmed by the owner per market.

## Common Mistakes

- Copying the HTML per language and translating inside it. The copies drift after the first design change.
- Translating the body and leaving the subject, preheader, alt text or footer in the source language.
- Setting `dir="rtl"` on `<body>` only. Several clients strip it, and the email arrives left-aligned.
- Flipping alignment with `text-align` only and leaving `align="left"` on the cell, or the reverse.
- A translated merge field (`{{Vorname}}`), which the sending tool prints as raw text.
- Concatenated sentences that cannot be reordered in the target language.
- A name merge field in a greeting that requires gender or case agreement.
- Testing with the placeholder `{{first_name}}` visible instead of a real value, so bidirectional problems with real names never show.
- Links to the source-language site from a translated email.
- Declaring a language finished before the automation was shown to pick it.

## Reference Files

- `references/rtl-email.md`: read before building any RTL version. Markup rules, mixed-direction lines, client behavior to test for.
- `references/translator-brief.md`: read when handing strings to a translator or drafting them with a model. A brief to copy and fill.
- `references/test-routine.md`: read before sending anything. The step-by-step test routine and the sign-off table.
- `references/worked-example.md`: read to see the sample project (Northwind Tools, 2 emails, English, German, Hebrew) explained file by file.
- `assets/sample/`: a working sample project to copy as a starting point.
