# Translator Brief

Fill in every bracket. Delete lines that do not apply. Send with the kit files and the manifest.

## Project

- Client and site: [company name], [site address]
- What the site is for and who reads it: [one or two sentences]
- Source language: [language, region]
- Target language: [language, region, for example Portuguese for Brazil]
- Volume: [files] files, [units] units, [words] words (see `MANIFEST.md`)
- Deadline: [date]
- Questions go to: [name, contact]

## Voice

- Form of address: [formal or informal "you", singular or plural]
- Tone in three words: [for example plain, warm, exact]
- Things we never say: [list, or "none"]
- Reference texts already approved in the target language: [links or "none"]

## What You Receive

Small HTML files. Each grey box is one unit: one sentence, label or message. Above each unit you see its id and a note that says what it is and where it shows.

```html
<div class="u" data-l10n-id="home-hero.a.see-prices.cea1" data-l10n-type="text"
     data-l10n-hash="0591d19a" data-l10n-note="Link (a.btn)">See prices</div>
```

Translate the content of each unit. Leave everything inside the opening `<div ...>` tag as it is.

## Rules

1. **Protected text.** Text in `<span class="l10n-dnt" translate="no">...</span>` is never translated or changed: [list the protected names]. Also placeholders such as `{name}` or `%s`, web addresses and email addresses. You may move it within the sentence.
2. **Graphic markers.** `<i class="l10n-ph" data-ph="1" translate="no"></i>` stands for an icon. Keep each marker once. Put it where the icon belongs in your sentence.
3. **Inline tags.** Keep `<a>`, `<strong>`, `<em>`, `<br>` around the words that match. Do not change `href` or other attributes.
4. **Attribute and script units** (`data-l10n-type="attr"` or `"js"`): plain text only, no tags.
5. **Plural forms.** Ids ending in `.one`, `.other` belong together. If your language needs more forms (`.zero`, `.two`, `.few`, `.many`), add a unit with the same id base and the matching ending. A form may leave the number placeholder out when your language spells the number as a word.
6. **Prices, phone numbers, dates of offers** appear as protected text. Leave them. They are set per market by the client.
7. **Length.** Notes give limits where the design has them. General guide: [buttons up to N characters, page title about 60, meta description about 155].
8. **Do not translate** file names, ids, or anything in `data-l10n-...` attributes.
9. **Unsure about meaning?** Ask. Do not guess on one-word units.

## Terminology

| Source term | Target term | Note |
|---|---|---|
| [term] | [approved translation] | [context] |

## Delivery

- Return the same files, same structure, as HTML. Or a JSON file of `"id": "translated content"`.
- Do not rename ids. File names may change.
- List open questions and units where you chose between two readings.
