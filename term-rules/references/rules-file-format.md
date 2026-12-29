# Rules File Format

`scripts/term_scan.py` reads one JSON file per language.

## Top Level

| Field | Type | Default | Meaning |
|---|---|---|---|
| `language` | string | none | For your records. The script does not use it |
| `word_boundaries` | true or false | true | true: a form matches only as a whole word. false: it matches anywhere, for scripts written without spaces between words |
| `ignore_marks` | true or false | false | true: optional combining marks may sit between the letters of a form (Hebrew vowel points, Arabic vowel marks and the elongation character, Latin combining accents) |
| `prefixes` | list of strings | empty | Particles that attach to the front of a word. A form also matches with up to `max_prefixes` of them in front, and the replacement keeps them |
| `max_prefixes` | number | 3 | How many attached particles may stack |
| `rules` | list | required | The rules |

## Rule

| Field | Required | Meaning |
|---|---|---|
| `id` | yes | Unique short name. Appears in the hit list |
| `type` | no | `forbidden` or `preferred`. A label for people. Matching is the same |
| `reason` | recommended | Shown in the hit list so the reviewer knows why |
| `decided_by` | recommended | For your records |
| `forms` | one of `forms` or `stem` | Object: each key is a form to find, each value is its replacement |
| `stem` | one of `forms` or `stem` | A string. Any whole word that contains it, and was not already matched by a form, is reported with an empty replacement |
| `exceptions` | no | Words or phrases. A hit that lies inside one of them is skipped and counted |
| `case_sensitive` | no | Default false |

## How Matching Works

1. For each rule, longer forms are tried before shorter ones, so `cheaper` wins over `cheap`.
2. With `word_boundaries` true, a form must not touch a letter or digit on either side (after any allowed prefixes). With `ignore_marks` true, combining marks count as part of the word.
3. Prefixes: zero to `max_prefixes` of the listed particles may precede the form, each optionally followed by a hyphen. The replacement is the same prefixes followed by the replacement form.
4. Case, when `case_sensitive` is false: an all-caps hit gets an all-caps replacement. A capitalized hit gets a capitalized replacement. Otherwise the replacement is used as written.
5. Stem hits come last and never overlap a form hit.
6. Exceptions are checked against the text around the hit.
7. The script does not parse HTML. It reports whether a hit appears to sit inside a tag (`inside-tag`) so the reviewer can judge.

What the script does not do:

- It does not know grammar. It will not fix agreement of adjectives or verbs after a noun changes.
- It does not adjust a prefix that should change with the new word.
- It does not understand meaning. A homograph is a hit like any other.

These are the reasons every hit is reviewed.

## Example: English

```json
{
  "language": "en",
  "rules": [
    {
      "id": "no-cheap",
      "type": "forbidden",
      "reason": "Reads as low quality. We say affordable.",
      "decided_by": "Brand owner, 2027-01",
      "forms": {"cheap": "affordable", "cheaper": "more affordable", "cheapest": "most affordable"},
      "stem": "cheap",
      "exceptions": ["cheap shot"]
    },
    {
      "id": "sign-in",
      "type": "preferred",
      "reason": "One verb for the action, same as the product interface.",
      "forms": {"log in": "sign in", "login": "sign-in", "log-in": "sign-in"}
    }
  ]
}
```

On the text `Cheap tools. Our CHEAPEST drill is cheaper. Cheaply made?` the hits are `Cheap` (suggest `Affordable`), `CHEAPEST` (suggest `MOST AFFORDABLE`), `cheaper` (suggest `more affordable`) and `Cheaply` (from the stem, no suggestion).

## Example: An RTL Language With Attached Particles

See `assets/term-rules.sample.json` (Hebrew). Points to note:

- `prefixes` lists the one-letter particles. A form then matches bare and with particles attached, and the particles are kept in the replacement.
- `ignore_marks` lets a form written without vowel points match text written with them.
- `stem` reports related words that are not in `forms`, and words with more stacked particles than `max_prefixes`.
- `exceptions` holds a technical phrase in which the word is the accepted term.

For Arabic, list the attached particles of Arabic in `prefixes` (conjunctions, prepositions and the article, as your reviewer specifies), and list forms with their suffixes, because pronoun and plural endings attach at the back.

## Example: A Script Without Spaces

```json
{
  "language": "ja",
  "word_boundaries": false,
  "rules": [
    {
      "id": "too-colloquial",
      "type": "forbidden",
      "reason": "Too colloquial for this audience.",
      "forms": {"激安": "お手頃価格"},
      "exceptions": ["激安堂"]
    }
  ]
}
```

With `word_boundaries` false the form matches anywhere, including inside longer words. Expect more false hits, and use `exceptions` for longer words that contain the form legitimately. `prefixes` is ignored in this mode.

## The Hit List (TSV)

Tab-separated, UTF-8 with a byte order mark so spreadsheet tools detect the encoding.

| Column | Edit it | Meaning |
|---|---|---|
| `decision` | yes | `y`, `n` or empty |
| `replacement` | yes | Text that will replace `matched` when decision is `y` |
| `matched` | no | Exact text found |
| `context` | no | Surrounding text, with the hit in double square brackets |
| `rule`, `type`, `reason` | no | From the rules file |
| `file`, `line`, `col` | no | Location |
| `where` | no | `text` or `inside-tag` |
| `offset`, `length`, `file_sha`, `hit_id` | no | Used by `apply` to verify that the file is unchanged. Do not edit or delete |

Keep all columns and the header row. If a spreadsheet tool changes the file format on save, export again as tab-separated UTF-8.

## One File Per Language

Do not merge languages into one rules file. Options such as `prefixes` and `word_boundaries` are per language, and scanning German content with Hebrew rules has no meaning. Scan each language's folders with that language's file.
