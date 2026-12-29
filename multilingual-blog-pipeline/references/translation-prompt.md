# Translation Prompt Template

A template for the AI first draft. It is text to adapt, not code. Use it with whatever model and interface you have. The same content serves as a brief for a human translator.

Three parts are fixed per language (role, rules, glossary) and one changes per article (the content).

## Template

```
You are translating a blog article for [COMPANY] from [SOURCE LANGUAGE] into [TARGET LANGUAGE, REGION].
Readers: [who reads the blog in this market].
The translation will be reviewed by a native editor. Write a publishable draft, not a literal one.

STYLE RULES
- Form of address: [formal / informal, with the pronoun].
- Tone: [three words].
- Sentences: short. Split long source sentences where the target language reads better that way,
  but do not add or remove information.
- Headings: [sentence case / as the language's convention].
- Numbers, dates, units, currency: [rules, for example decimal comma, metric units, keep currency as in source].
- Punctuation: [rules, for example quotation marks of the language, no exclamation marks].
- Do not add claims, examples or calls to action that are not in the source.

TERMS
Use these translations every time:
[source term] = [target term]
...
Never use these words. Use the replacement:
[forbidden] -> [replacement] ([reason])
...
Keep these exactly as written, in the source script:
[brand, product and feature names]

STRUCTURE
- You receive a JSON object with these fields: title, summary, meta_description, image_alt, body_html.
- Return a JSON object with exactly the same fields and nothing else.
- body_html: keep every HTML tag, in the same order. Do not add, remove or rename tags.
  You may move inline tags to the words that carry the same meaning.
- Do not translate the content of <code> and <pre>.
- Do not change href or src values. [Or: change internal links from /blog/... to /[lang]/blog/...]
- title: natural for a reader searching for this topic, at most [N] characters.
- meta_description: one or two sentences, at most [N] characters, not a copy of the title.
- image_alt: describe the image in the target language.

IF UNSURE
- If a term has no agreed translation and matters to the meaning, keep your best choice and list it
  under a field "notes" as: source term, your choice, why.
- If a sentence refers to something that does not exist in the target market, translate it faithfully
  and add a note. Do not adapt facts on your own.

ARTICLE
[JSON with the five content fields]
```

If you allow a `notes` field in the answer, remove it before saving the translation file and pass the notes to the reviewer.

## Notes On Using It

- Send content fields only. Slug, dates, image URLs and categories are not the translator's business, and leaving them out means they cannot be changed.
- Send the glossary entries that occur in this article plus the short list of forbidden words. A very long glossary in every request dilutes the instruction.
- Long articles: translate in one request if the model's limits allow, so terms stay consistent across the article. If you must split, split at `<h2>` boundaries and give each part the previous heading for context.
- Keep the rules text in one versioned file per language and paste from it. Record the version in the translation file.
- Do not ask the model to "improve" the article. Improvement belongs in the source, so all languages get it.

## Checks Right After The Draft

Run these before any person spends time reading. A failed check goes back to drafting, not to review.

| Check | How |
|---|---|
| All fields present and non-empty | `blog_status.py status` reports `problem` |
| Tag sequence of the body equals the source | Same report |
| Forbidden terms absent | Scan with the `term-rules` skill's script or a search |
| Do-not-translate names intact | Search for each name |
| Source-language leftovers | Read headings and list items, where untranslated fragments hide |
| Title and description length | Count characters, then judge by eye |
| Links | Internal links localized or left for the build, per your rule |
| Punctuation rules | Search for characters your style forbids |

## What The Draft Cannot Tell You

- Whether the title matches what people in that market search for.
- Whether a correct word carries a wrong connotation there.
- Whether an example, a law, a holiday or a unit makes sense locally.
- Whether the tone suits the audience.

These are the reviewer's job. Give reviewers this list so they know what to look for beyond typos.
