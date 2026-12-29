# Segmentation Rules

How `scripts/build_tmx.py` decides where a sentence ends, what it gets wrong, and how to adapt it.

## The Rule In One Line

Cut after a sentence-end mark, plus any closing quotes and closing tags, when white space follows and the next visible character can start a sentence. Chinese and Japanese marks need no white space.

## Sentence-End Marks

| Mark | Scripts | Needs a space after |
|---|---|---|
| Period, question mark, exclamation mark and the ellipsis character | Latin, Cyrillic, Greek, Hebrew and many more | Yes |
| Arabic question mark, Urdu full stop | Arabic script | Yes |
| Danda | Devanagari and related scripts | Yes |
| Armenian full stop, Ethiopic full stop | Armenian, Ethiopic | Yes |
| Ideographic full stop, full-width exclamation and question marks | Chinese, Japanese | No |

Not treated as sentence ends: colon, semicolon, line breaks inside a unit, `<br>`.

## What Can Start A Sentence

- An upper-case letter in scripts with case.
- Any letter in scripts without case (Hebrew, Arabic, Thai, Chinese, Japanese, Korean, Indic scripts).
- A digit.
- Any of these after opening quotes, opening brackets, inverted Spanish marks, or opening tags.

A lower-case letter after a period does not start a sentence. This keeps `e.g. the` and `approx. two` together even when the abbreviation is not listed.

## Protections

| Case | Example | Behavior |
|---|---|---|
| Decimal or version number | `1.4 kg`, `v2.0` | No space after the period, so no cut |
| Period inside a tag | `<a href="a.b.html">` | Tags are skipped entirely |
| Listed abbreviation | `e.g.`, `i.e.`, `vs.`, `Dr.`, `Mr.`, `Prof.`, `St.` | No cut |
| Numeric abbreviation before a digit | `No. 5`, `p. 12`, `Fig. 3`, `approx. 30` | No cut. Before a word, a cut is allowed ("He said no. Then...") |
| Single upper-case initial | `J. Smith` | No cut |
| List number opening the unit | `1. First step` | No cut |
| Run of marks | A question mark followed by an exclamation mark, `...` | Treated as one end |
| Closing quote or closing tag after the mark | `"It is quiet." We`, `end.</b> Next` | The quote or tag stays with the first sentence |

## Known Limits

Be open about these with the user. None of them creates a wrong pair, because unequal counts keep the unit whole. They only reduce how many sentence pairs you get.

- An abbreviation that is not listed, followed by a capitalized word (`Corp. Northwind`), is cut. Add it with `--abbrev`.
- An abbreviation at the true end of a sentence (`... tools etc. Then ...`) is handled only for abbreviations not in the list. For listed ones the sentence is not cut there.
- Thai, Lao, Khmer and Burmese often use a space, not a mark, between sentences. The script does not split them. Units in these languages stay whole unless the source also has one sentence.
- A sentence that ends without a mark before a `<br>` is not cut.
- Quoted speech with the mark inside and a lower-case continuation (`"Stop." he said`) is not cut, which is correct.
- Abbreviations in the target language with internal quote marks (Hebrew `ד"ר`) contain no period and cause no problem. Target-language abbreviations with periods (German `z.B.`, `bzw.`, Spanish `p.ej.`, French `p.ex.`) are partly built in. Add the ones your content uses.

## Extra Abbreviations File

Plain text, UTF-8, one abbreviation per line, without the final period. Lines that start with `#` are comments. Case does not matter.

```
# company forms
gmbh
s.a
pty
# titles
ing
dipl
```

The same file is applied to both source and target.

## Matching A Specific CAT Tool

CAT tools segment the source with their own rules, and the best match rates come when the TM segments look like the tool's segments. You do not need identical rules. You need the same result on your content.

1. Ask the translator to import one source file into their tool and export the segments, or tell you the segment count for that file.
2. Compare with the number of sentence segments the script produced for the same file.
3. Where they differ, look at the first few differences. They are almost always abbreviations or a break rule on colons or line breaks.
4. Add abbreviations, or agree that the translator adjusts the tool's exception list. Regenerate.

If the tool is set to paragraph segmentation, the whole units are the ones that match. Keep the default, which writes both.

## When To Stop Tuning

Stop when the unequal rate is a few percent and a spot check of the report shows real merges and splits by the translator, not rule failures. Further tuning has little return, because the whole-unit entries still give exact matches for those units.
