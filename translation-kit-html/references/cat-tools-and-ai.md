# Handing The Kit To CAT Tools And AI Translators

## CAT Tools

Kit files are plain, valid HTML. Any CAT tool with an HTML filter can import them, for example memoQ, Trados Studio, Phrase, Smartcat, Wordfast, OmegaT. Settings to check in the tool's HTML filter before the first import:

| Setting | Wanted | Why |
|---|---|---|
| Respect `translate="no"` | On | Protected spans and graphic markers become locked or non-translatable tags. |
| Segmentation | Sentence level is fine. Units stay separate because each is a block element. | A multi-sentence unit will be split into segments inside the tool and joined again on export. |
| Translatable attributes | None needed | Attribute text is already its own unit. Turn off attribute extraction, so `data-l10n-note` is not offered for translation. |
| Inline tags | `a`, `strong`, `em`, `b`, `i`, `span`, `br`, `code` as inline | Otherwise a link splits a sentence into two segments. |
| Entities and encoding | UTF-8 in and out | Files declare UTF-8. |
| Export | "Target file in original format" | The return must be HTML with the same `div` elements. |

Run one file through the tool and back before sending the whole kit. Apply it with `--check`. If nothing is refused and no inline tag warnings appear, the filter is set correctly.

Notes are in the `data-l10n-note` attribute and in the visible label above each unit when the file is opened in a browser. Many tools do not show attributes to the translator. Send the manifest and tell translators to keep the source file open in a browser next to the tool. Some tools can map an attribute to a comment field, check the filter options.

The target file from a CAT tool keeps the source `data-l10n-hash`. That is what lets the apply step see which source version was translated.

If a tool strips the protection spans but keeps the text, the apply script puts the spans back. If it changes the protected text itself, the unit is refused.

### Translation Memory

Units that repeat word for word are listed in the manifest as repeats. A tool with a translation memory fills them from the first occurrence. After a source change, derived ids change but the sentences are still in the memory, so most "new" units are confirmed in seconds. Keep the memory of each language with the project. To build a memory from an existing translated site, see the `sentence-level-tmx` skill.

## AI Translators

Export with `--json`. `units.json` is a list of objects: `id`, `type`, `group`, `hash`, `words`, `note`, `source`.

### Batching

- One group (one kit file) per request, so the model sees a page section in reading order.
- Keep a batch under roughly 1,500 words of source text. Larger batches raise the rate of dropped units.
- Send the shared groups (navigation, footer) first and include their approved translations as reference in later requests, so menu names match body text.

### What The Request Must Contain

1. The brief (`assets/translator-brief.md`), filled in: audience, form of address, tone, protected terms, glossary.
2. The rules, stated as rules:
   - Translate the `source` of each unit into [language].
   - Return one JSON object: each key an id from the input, each value the translated content. All ids, no extras.
   - Keep every `<span class="l10n-dnt" ...>...</span>` with its text unchanged. Keep every `<i class="l10n-ph" ...></i>` exactly once.
   - Keep inline tags around the matching words. Do not change attributes.
   - Units of type `attr` and `js` are plain text: no tags apart from the protection spans.
   - Use the `note` for context. Do not translate the note.
   - If a unit cannot be translated without more context, translate it as well as possible and list its id under a key `"_questions"` with the question.
3. The units of the batch, as JSON.

Remove the `_questions` key before applying, and answer the questions.

### Checking The Answer

Apply with `kit_apply.py --from answer.json`. The script refuses units with missing placeholders, changed protected text, missing markers, tags in plain units, script tags, or empty content. For refused units, send only those back with the refusal reason and ask for a corrected value. Two rounds usually settle it. After that, fix by hand or ask a translator.

What the script cannot check, and a person must:
- Meaning, tone and form of address.
- Consistent terms across batches.
- One-word units translated in the wrong sense.
- Text that is correct but too long for its place. The `localization-verify` skill has a browser check for overflow.
- Right-to-left sentences with embedded names or numbers. See the `rtl-ltr-bidi` skill.

State plainly to the user which locales were machine translated and whether a person has reviewed them.

### Privacy

The kit contains only text that is on the public site or about to be. Still, do not send unpublished pricing, legal drafts or personal data to an outside service without the owner's consent. The scripts of this skill run locally and send nothing.
