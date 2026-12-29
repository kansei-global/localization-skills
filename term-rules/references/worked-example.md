# Worked Example: Northwind Tools In Hebrew

Northwind Tools is an invented company at example.com. Its English site talks about "aggressive growth" and "aggressive pricing" for distributors. The Hebrew translation used the borrowed adjective that sounds like the English word. A Hebrew-speaking manager reads the site after launch and says the word must go: in everyday Hebrew it describes a violent person or a harsh medical treatment, and in a headline about a business partner it reads as a threat.

## 1. The Rule

The market owner decides, with the native reviewer: never use the borrowed adjective in business copy. Use the Hebrew word for "accelerated" in every form.

One exception: on the product safety page the adjective appears in the fixed phrase for a harsh cleaning agent, where it is the accepted term. That page uses it correctly.

The rule goes into the rules file first (`assets/term-rules.sample.json` shows it):

- `forms`: masculine and feminine, singular and plural, and the related noun, each with its replacement in the matching form.
- `stem`: the shared letters, to report anything else.
- `prefixes`: the one-letter particles that attach to Hebrew words.
- `ignore_marks`: true, because two headings are written with vowel points.
- `exceptions`: the two forms of the safety phrase.

## 2. Scan

Hebrew content lives in site kit files, built pages, emails, articles and the project's TMX. All are scanned in one run:

```
python3 scripts/term_scan.py scan --rules term-rules.he.json --out hits.tsv \
    l10n/he site/he emails/he articles/he memory/northwind_en-US_he-IL.tmx
```

Result: 38 hits in 22 files, 3 skipped as listed exceptions, 4 without a suggested replacement.

The distinct matched forms show what a dictionary-form search would have missed:

| Matched | Count | Suggested |
|---|---|---|
| masculine singular, bare | 7 | replacement adjective |
| feminine singular, bare | 9 | feminine replacement |
| adjective with the article attached | 11 | same particle + replacement |
| adjective with a conjunction and the article | 3 | same particles + replacement |
| plural forms | 3 | plural replacement |
| related noun | 1 | replacement noun |
| word with four stacked particles | 1 | none (over `max_prefixes`, reported by stem) |
| adverb and other derived words | 3 | none (reported by stem) |

A search for the dictionary form would have found 7 of 38.

## 3. Review

The native reviewer opens `hits.tsv` in a spreadsheet tool and decides every row:

- 30 rows: `y` as suggested.
- 2 rows: `y` after editing the replacement, because "accelerated" does not fit a price and the sentence was rewritten with "competitive" in the `replacement` cell. This became a second entry in the rule notes.
- 4 rows with no suggestion: replacement typed in.
- 1 row inside a tag: it was an `alt` text. `y`.
- 1 row: `n`. A quoted sentence from a client, left as said.

## 4. Apply And Verify

```
python3 scripts/term_scan.py apply --hits hits.tsv
python3 scripts/term_scan.py apply --hits hits.tsv --write
python3 scripts/term_scan.py scan --rules term-rules.he.json --out hits2.tsv l10n/he site/he emails/he articles/he memory
```

The dry run lists 37 replacements in 22 files. After `--write`, the second scan reports 1 hit: the client quote. It is added to `exceptions`, and the next scan reports zero.

The reviewer reads the changed headlines and the two rewritten sentences on the rendered pages. One navigation label is now longer and wraps on a phone. It is shortened.

## 5. Sync

- The project TMX was part of the scan, so it already carries the new wording. It is also regenerated from the corrected kit files to be sure both agree.
- The freelance translator keeps a memory in their own tool. They get the rule, the reason, the new TMX and the request to let it overwrite older entries. They confirm two days later.
- The term list used for AI first drafts of articles gets the forbidden word and its replacement.
- The owner is asked whether the English should change too. Answer: no, the English word is routine in that market. The decision is recorded so nobody asks again.
- Not file-based: the Hebrew sales deck and one video's subtitles. Listed as open items with an owner.

## 6. Record

Change log row: date, rule `no-aggressive`, 37 replacements in 22 files, TMX regenerated, translator told and confirmed, source-language decision recorded, two open locations.

The scan with `--fail-on-hits` is added to the pre-publish check. Three weeks later it fails on a new article: the AI draft step had been run from an old copy of the prompt. The prompt copy is fixed, and the article is corrected before it goes live.
