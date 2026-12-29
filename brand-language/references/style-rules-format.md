# Style Rules File Format

`voice_lint.py` reads one JSON object. Every key is optional. Start from `assets/style-rules.example.json`.

## Top-Level Keys

| Key | Type | Meaning |
|---|---|---|
| `banned_words` | list | Single words. Matched as whole words, case-insensitive |
| `banned_phrases` | list | Multi-word phrases. Any run of white space between the words matches |
| `banned_patterns` | list | Regular expressions (Python syntax) for anything else |
| `banned_characters` | list | Single characters such as certain dashes or the ellipsis character |
| `names` | list | Correct spelling of names, with the wrong forms to catch |
| `style` | object | Mechanics: lengths, exclamation marks, capitals, heading case |

## Entries

`banned_words` item:

| Field | Required | Meaning |
|---|---|---|
| `term` | yes | The word |
| `replace` | no | Suggestion shown to the writer |
| `severity` | no | `error` (default) or `warning` |
| `inflect` | no | `true` (default) also catches simple English endings: s, es, d, ed, ing, ly. Set `false` for other languages or when the endings cause false hits |
| `note` | no | Shown when `replace` is absent |

`banned_phrases` item: `term`, `replace`, `severity`, `note`.

`banned_patterns` item: `regex` (required), `message`, `replace`, `severity`. In JSON, write each backslash twice.

`banned_characters` item: `char` (required, may be written as a `\u` escape), `name`, `replace`, `severity`.

`names` item: `correct` (required) and `wrong` (list). Wrong forms are matched case-sensitively, so list each variant.

## Style Keys

| Key | Type | Meaning |
|---|---|---|
| `max_sentence_words` | number | Warn on longer sentences. 0 or absent turns it off |
| `max_avg_sentence_words` | number | Warn if the file average is higher |
| `max_paragraph_sentences` | number | Warn on longer paragraphs |
| `allow_exclamation` | boolean | `false` makes every exclamation mark an error |
| `allow_all_caps_words` | boolean | `false` warns on words of four or more capitals |
| `all_caps_allow` | list | Acronyms that are fine |
| `heading_case` | string | `title` or `sentence`. Checks Markdown headings only |
| `small_words` | list | Words kept lowercase in Title Case. Replaces the built-in list |
| `proper_nouns` | list | Words allowed to keep a capital in sentence case |
| `no_repeated_words` | boolean | Warn on "the the" |

## What Is Skipped

- Markdown: fenced code blocks, inline code, link targets and bare URLs.
- HTML: tags, comments, `script` and `style` content.
- Table rows and horizontal rules are not counted as sentences.

## Limits

- Sentence and word counts assume a language that separates words with spaces. For Chinese, Japanese, Thai and similar, set the length keys to 0 and rely on the vocabulary lists.
- Inflection handling is a simple English heuristic. For other languages, list each form or use `banned_patterns`.
- Title Case rules differ between style manuals. The check uses one common convention: capitalize everything except the small words, and always capitalize the first and last word.
- The linter reads files as UTF-8.
- A clean report means the mechanics are right. It says nothing about tone, accuracy or whether the piece is any good.

## Use In A Workflow

```
python3 scripts/voice_lint.py content/*.md --rules style-rules.json
```

The exit code is 1 when any error-level finding exists, so the command can gate a publishing step. Keep rules that are matters of taste at `warning` level so the gate only stops real violations.
